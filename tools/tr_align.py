#!/usr/bin/env python3
"""Are the translations cut where the Greek sections are cut? For texts whose translations carry no speaker names, where
speaker_check.py sees nothing. Two comparisons; neither changes any data: the proposals are read first, applied moves are logged
in tools/tr_section_moves.tsv.
usage: tr_align.py TEXT [CUTS.json]        an old Russian translation (ru) against the site's own Russian version (ru2), word by word:
                                           per section the shift in words, the proposed cut ‖ and the start of the section in ru2
       tr_align.py --greek TEXT [LANG …]   every translation against the Greek sections themselves (narrative prose: stage A05 of the
                                           profile "prose"). Which translation words go with which Greek lemma is learned from the
                                           whole work (all its books) and from the meanings on the cards; for each boundary the words
                                           on both sides are weighed: do they belong to the Greek before or after the cut? Reported:
                                           boundaries where another cut fits clearly better, sections whose Greek ends a sentence and whose
                                           translation does not (or the reverse), empty sections, keys without a Greek section.
                                           It sees displaced clauses with content words, not a wrong conjunction (see test_xenophon.py)."""
import collections, glob, json, math, os, re, sys, unicodedata as U
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def ru_ru2():
    """the old mode: ru against ru2"""
    import bisect
    d = json.load(open(os.path.join(R, 'data', sys.argv[1] + '.json'), encoding='utf8')); T = d['tr']; ks = list(T['ru2'])
    def toks(D):
        t=[];b={}
        for k in ks:
            b[k]=len(t); t+=[(m.group(0)) for m in re.finditer(r'\S+',D[k])]
        return t,b
    KT,KB=toks(T['ru']); NT,NB=toks(T['ru2'])
    SYN={'одно':'един','одни':'един','одну':'един','одного':'един','сред':'сере','инаг':'друг','ино':'друг','иное':'друг','сущн':'быти','образ':'очер'}
    def st(w):
        w=U.normalize('NFD',w.lower()); w=''.join(c for c in w if c.isalpha()).replace('ё','е')
        s=w[:4]; return SYN.get(w,SYN.get(s,s))
    a=[st(w) for w in KT]; b=[st(w) for w in NT]
    cf=collections.Counter(a)+collections.Counter(b)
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

# ---------- translations against the Greek ----------
GLOSS = {'en': 3, 'ru': 4, 'ru2': 4, 'ka': 6}          # which meaning of the card is in the language of the translation
STOP = 0.12                                          # a word found in more than this share of the sections says nothing about its place
def stem(w, lang):
    """a crude stem: enough to bring the forms of one word together"""
    w = ''.join(c for c in U.normalize('NFD', w.lower()) if c.isalpha()).replace('ё', 'е')
    return w[:5] if lang == 'en' else w[:4]
def split(t): return re.findall(r'\S+', t)
def books(text):
    """the data files of the whole work: {name: data}"""
    fam = re.sub(r'-\d+$', '', text); D = os.path.join(os.environ.get('ANAGNOSIS_ROOT', R), 'data')
    fs = [f for f in glob.glob(os.path.join(D, fam + '*.json')) if re.fullmatch(rf'{fam}(-\d+)?\.json', os.path.basename(f))]
    return {os.path.basename(f)[:-5]: json.load(open(f, encoding='utf8')) for f in sorted(fs)}
def greek(d):
    """[(section, set of lemma numbers' headwords)] in the order of the text"""
    return [(f'{p[0]}.{s[0]}', {d['L'][w[1]][0] for w in d['W'][s[2][0] - 1:s[2][1]]}) for p in d['pages'] for s in p[1]]
class Weigher:
    """how strongly a translation word goes with a Greek lemma, learned from the sections of the whole work"""
    def __init__(self, D, lang):
        self.lang = lang; self.lem, self.wrd, self.co = collections.Counter(), collections.Counter(), collections.defaultdict(collections.Counter); self.gl = collections.defaultdict(set); n = 0
        for d in D.values():
            T = (d.get('tr') or {}).get(lang) or {}
            for k, G in greek(d):
                ws = {stem(w, lang) for w in split(T.get(k, ''))} - {''}
                if not ws: continue
                n += 1; self.lem.update(G); self.wrd.update(ws)
                for l in G: self.co[l].update(ws)
            for l in d['L']:
                g = l[GLOSS[lang]] if lang in GLOSS and len(l) > GLOSS[lang] else ''
                self.gl[l[0]] |= {stem(w, lang) for w in split(str(g)) if len(w) > 3}
        self.n = max(n, 1)
    def score(self, w, G, home, away):
        """best association of the word with a lemma of the section G; what these two sections themselves taught is taken out"""
        nw = self.wrd[w]
        if not w or nw > max(6, STOP * self.n): return 0.0
        best = 0.0; light = 1 / (1 + math.log(max(nw, 1)))
        for l in G:
            nl = self.lem[l]; c = self.co[l][w] - sum(l in g and w in t for g, t in (home, away))
            if c > 0: best = max(best, 2 * c / (nl + nw) * (c / (c + 1)))
            if w in self.gl[l]: best = max(best, .35 + .4 * light)
        return best
def cut(W, A, B, ta, tb):
    """(gain, best cut, present cut, words): how much better another place between these two sections would fit"""
    wa, wb = split(ta), split(tb); w = wa + wb; st = [stem(x, W.lang) for x in w]; sa, sb = {*st[:len(wa)]}, {*st[len(wa):]}; memo = {}
    def d(x):
        if x not in memo: memo[x] = W.score(x, A, (A, sa), (B, sb)) - W.score(x, B, (A, sa), (B, sb))
        return memo[x]
    acc = [0.0]
    for x in st: acc.append(acc[-1] + d(x))
    total = acc[-1]; now = len(wa); val = lambda c: 2 * acc[c] - total - (0 if c == now or re.search(r'[.!?;·:,»”")—]$', w[c - 1]) else .5)
    c = max(range(1, len(w)), key=lambda c: (val(c), -abs(c - now))) if len(w) > 1 else now
    return val(c) - val(now), c, now, w
GR_END, TR_END = re.compile(r'[.;][\]⟩†)]*$'), re.compile(r'[.!?;:…][»”"’\')\]]*$')
def stops(greek_text, tr_text):
    """does the translation of a section end where its Greek ends: at the end of a sentence or within one"""
    g, t = greek_text.strip(), tr_text.rstrip(' ')
    if GR_END.search(g) and not TR_END.search(t): return 'the Greek sentence ends here, the translation runs on'
    if not re.search(r'[.;·:][\]⟩†)]*$', g) and re.search(r'[.!?][»”"\')\]]*$', t): return 'the Greek sentence runs on, the translation ends here'
GAIN, WORDS = 0.5, 3                                 # reported from this gain and this shift in words on
def cuts(text, langs=None, gain=GAIN, D=None):
    """rows (lang, section, shift in words, gain, context); and how many section starts were looked at"""
    D = D or books(text); d = D[text]; G = greek(d); GT = {f'{p[0]}.{s[0]}': s[1] for p in d['pages'] for s in p[1]}; out, n = [], 0
    for lang in langs or sorted(d.get('tr') or {}):
        T = d['tr'][lang]; W = Weigher(D, lang); keys = [k for k, _ in G]
        out += [(lang, k, 0, 0, 'no translation of this section') for k in keys if not str(T.get(k, '')).strip()]
        out += [(lang, k, 0, 0, 'the Greek has no such section') for k in T if k not in keys]; n += len(keys)
        for (ka, A), (kb, B) in zip(G, G[1:]):
            ta, tb = str(T.get(ka, '')), str(T.get(kb, ''))
            if not ta.strip() or not tb.strip(): continue
            g, c, now, w = cut(W, A, B, ta, tb); e = stops(GT[ka], ta)
            if e: out.append((lang, kb, 0, 0, f'{e}: {ka} «… {ta[-60:]}» ‖ {kb} «{tb[:60]} …»'))
            if g >= gain and abs(c - now) >= WORDS:
                lo, hi = min(c, now), max(c, now); mid = ' '.join(w[lo:hi]); mid = mid if len(mid) < 160 else mid[:75] + ' … ' + mid[-75:]
                out.append((lang, kb, c - now, round(g, 2), (f'these words of {ka} seem to belong to {kb}' if c < now else f'these words of {kb} seem to belong to {ka}') + f': «{mid}»'))
    return out, n
def main():
    if sys.argv[1:2] != ['--greek']: return ru_ru2()
    text = sys.argv[2]; out, n = cuts(text, sys.argv[3:] or None)
    for r in out: print('\t'.join(map(str, (text, *r))))
    print(f'CHECKED\t{n}\tsection starts; reported {len(out)}')
if __name__ == '__main__': main()
