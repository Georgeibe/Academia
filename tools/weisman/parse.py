import sys,re,json,csv,unicodedata as u
sys.path.insert(0,'/tmp/wvp')
from merge import page, rows
from ru import fixword
GR=re.compile(r'[Ͱ-Ͽἀ-῿]'); CY=re.compile(r'[а-яёА-ЯЁѣіъ]')
def p(s): return ''.join(c for c in u.normalize('NFD',s) if not u.combining(c)).lower().replace('ς','σ')
def ruok(w):
    f,ok=fixword(w); return ok is True and len(w)>2
def pwidth(n):
    with open(f'/tmp/wv/ocr2/{n}.g.tsv',encoding='utf-8') as fh:
        fh.readline(); return int(fh.readline().split('\t')[8])
def pdims(n):
    with open(f'/tmp/wv/ocr2/{n}.g.tsv',encoding='utf-8') as fh:
        fh.readline(); r=fh.readline().split('\t'); return int(r[8]),int(r[9])
def entries(n):
    """-> list of [lines, is_start]; the first item of a page may continue the last entry of the previous page"""
    L=page(n,ruok); W,H=pdims(n); out=[]
    if not L: return out
    top=min(t for _,_,t in L)
    cols=[[l for l in L if l[1]<W*0.5],[l for l in L if l[1]>=W*0.5]]
    for ci,col in enumerate(cols):
        if not col: continue
        lefts=sorted(x for _,x,_ in col); m=lefts[len(lefts)//10] if len(lefts)>9 else lefts[0]
        for i,(t,x,y) in enumerate(col):
            if y < top + H*0.012: continue                        # running head (first line of the page)
            t2=re.sub(r'^[^\wͰ-Ͽἀ-῿]+','',t)
            start = x < m + W*0.012
            if start or not out: out.append([[t2 if start else t], start])
            else: out[-1][0].append(t)
    return out
def join(lines):
    s=''
    for l in lines:
        l=l.strip()
        if s.endswith('-') and l[:1].islower(): s=s[:-1]+l
        else: s=(s+' '+l).strip()
    return s
def head(s):
    h=re.split(r'[,\s]',s,maxsplit=1)[0]
    h=h.replace('ϑ','θ').replace('ϐ','β').replace('ϰ','κ').replace('ϕ','φ')
    h=re.sub(r'[-=‐‑–]','',h)
    return h if h and all(GR.match(c) or u.combining(c) for c in u.normalize('NFD',h)) else None
def clean(s):
    s=s.replace('ϑ','θ').replace('ϐ','β').replace('ϰ','κ')
    toks=s.split(' '); out=[]
    for i,t in enumerate(toks):
        if CY.search(t) and not GR.search(t):
            core=re.sub(r'^[^\wа-яёА-ЯЁ]+','',t)
            AB={'позд','поэт','эп','ион','дор','ат','атт','ср','пр','стр','наст','прош','буд','ао','н','вм','соб','напр','ок','сокр','прил','нар','зн','мн','ед','л','т','е','ж','м','им','род','дат','вин','зв','пов','усл','неопр','прич','см','ст','ч','сущ','особ','перен','гр','лат','рим','др','нов','ново','безл','страд','действ','возвр','перех','непер','ср','субст','част','отриц','вопр','относ','указ','нзд','ноЗд','нозд','поЗд','норд','позл','поэд','1он','10н','юн','п09т','тж','тк','кр','сравн','превосх','собир','уменьш','увел','вр','пер','употр','ионич','дорич','эол','поздн','наз','дв','обл'}
            if re.fullmatch(r'([а-яёА-ЯЁѣіъЗ1-9]{1,7})\.[,;:)]?',core) and core.split('.')[0].replace('ъ','') in AB:     # abbreviation: only modernise
                from ru import modern
                f=modern(t)
                f=re.sub(r'^(ноЗд|нозд|поЗд|норд|позл|поэд)\.','позд.',f); f=re.sub(r'^(1он|10н|юн)\.','ион.',f); f=re.sub(r'^п09т\.','поэт.',f)
                out.append(f)
            else:
                f,ok=fixword(t); out.append(f)
        else: out.append(t)
    s=' '.join(out)
    s=re.sub(r'^(\S+,?\s+(?:\S+,\s+)?)8\.',r'\g<1>3.',s)          # "3." (three endings) is often read as "8."
    s=re.sub(r'(?<=, )6(?=[,.\s])','ὁ',s); s=re.sub(r'(?<=, )тб(?=[,.\s])','τό',s); s=re.sub(r'(?<=, )й(?=[,.\s])','ἡ',s)
    s=re.sub(r'\b(отъ|въ|къ|изъ|съ)\b',lambda m:m.group(1)[:-1],s)
    return s
if __name__=='__main__':
    for n in map(int,sys.argv[1:]):
        for e,st in entries(n):
            j=join(e); print(st, head(j),'|',clean(j)[:160])
