import subprocess,re,os
env=dict(os.environ,LANG='C.UTF-8',LC_ALL='C.UTF-8')
_hp=subprocess.Popen(['hunspell','-d','ru_RU','-a','-i','utf-8'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,encoding='utf-8',env=env,bufsize=1)
_hp.stdout.readline()
import json as _j
try: _cache={k:tuple(v) for k,v in _j.load(open('/tmp/wvp/hcache.json')).items()}
except Exception: _cache={}
def savecache(): _j.dump(_cache,open('/tmp/wvp/hcache.json','w'),ensure_ascii=False)
def hs(w):
    """-> (ok, suggestions)"""
    if w in _cache: return _cache[w]
    _hp.stdin.write('^'+w+'\n'); _hp.stdin.flush()
    out=[]
    while True:
        l=_hp.stdout.readline()
        if l.strip()=='' : break
        out.append(l.rstrip('\n'))
    r=(False,[])
    if out and out[0][:1] in '*+-': r=(True,[])
    elif out and out[0].startswith('&'):
        r=(False,[s.strip() for s in out[0].split(':',1)[1].split(',')])
    _cache[w]=r; return r
CYR='а-яёА-ЯЁѣѢіІѳѲѵѴъЪ'
def modern(w):
    s=w
    if re.search('[а-яё]',s): s=re.sub(r'(?<=[а-яёв])0|0(?=[а-яё])','о',s)
    s=re.sub(r'(?<=[а-яё])[1!|](?=[а-яё])','и',s)          # удовольств!ю, удивлен1е
    s=re.sub(r'(?<=[а-яё])[1!|]$','и',s)
    s=re.sub(r'(?<=[а-яёА-ЯЁ])[$®©]','ѣ',s); s=re.sub(r'(?<=[а-яё])Ё(?=[а-яё])','ѣ',s)
    s=re.sub(r'(?<=[а-яё])З(?=[а-яё])','з',s); s=re.sub(r'(?<=[а-яё])В(?=[а-яё])','ѣ',s); s=re.sub(r'(?<=[а-яё])Ъ(?=[а-яё])','ѣ',s)
    s=re.sub(r'(?<=[а-яё])[Ёё](?=[а-яё])','ѣ',s) if False else s
    s=s.replace('ѣ','е').replace('Ѣ','Е').replace('і','и').replace('І','И').replace('ѳ','ф').replace('ѵ','и')
    s=re.sub(r'ъ$','',s); s=re.sub(r'ъ(?=[^а-яё])','',s)
    s=re.sub(r'(?<=[а-яё]{2})аго$','ого',s); s=re.sub(r'(?<=[а-яё]{2})яго$','его',s)
    s=re.sub(r'^(без|из|раз|воз|вз|низ|чрез|через)с',lambda m:m.group(1)+'с',s)
    return s
def lev(a,b):
    if abs(len(a)-len(b))>2: return 9
    d=list(range(len(b)+1))
    for i,ca in enumerate(a,1):
        pr=d[0]; d[0]=i
        for j,cb in enumerate(b,1):
            cur=d[j]; d[j]=min(d[j]+1,d[j-1]+1,pr+(ca!=cb)); pr=cur
    return d[-1]
CONF=[set('нпиклйц'),set('шщиц'),set('зэвезс'),set('ьъыб'),set('оасе'),set('гтп'),set('ия'),set('ю'+'ио'),set('лд'),set('жх'),set('уч')]
def ocr_like(a,b):
    """one-letter difference that OCR typically makes (н/п/и, ш/щ, з/э, ь/ъ, о/а/с/е, г/т/п, л/д …), or a dropped/extra letter"""
    if len(a)!=len(b): return True
    d=[(x,y) for x,y in zip(a,b) if x!=y]
    return len(d)==1 and any(d[0][0] in g and d[0][1] in g for g in CONF)
def fixword(w):
    """returns (fixed, ok)"""
    m=re.match(r'^([^а-яёА-ЯЁ]*)(.*?)([^а-яёА-ЯЁ]*)$',modern(w))
    pre,core,post=m.groups()
    if not core or not re.fullmatch(r'[а-яёА-ЯЁ-]+',core) : return pre+core+post, None
    if len(core)<=2: return pre+core+post, True
    ok,sug=hs(core)
    if ok: return pre+core+post, True
    # old-style forms: ыя->ые/ие, -ія
    for alt in (re.sub(r'ыя$','ые',core), re.sub(r'ия$','ие',core), re.sub(r'ыя$','ой',core)):
        if alt!=core and hs(alt)[0]: return pre+alt+post, True
    if core[:1].isupper():                      # names: only modernised, never "corrected"
        return pre+core+post, False
    # ѣ misread as ф, %, Ъ, Ё, В, &, $ ... inside a word: try е in each such place first
    c0=core
    for i,ch in enumerate(c0):                   # "ні" read as "ш": собираше -> собирание
        if ch=='ш' and i>2:
            t=c0[:i]+'ни'+c0[i+1:]
            if hs(t)[0]: return pre+t+post, True
    for i,ch in enumerate(c0):
        if ch in 'ф%ЪЁВ&$®' and 0<i<len(c0)-1:
            t=c0[:i]+'е'+c0[i+1:]
            if hs(t)[0]: return pre+t+post, True
    if sug:
        c=core.lower()
        sc=lambda s:(lev(c,s.lower()) + 0.5*abs(len(s)-len(c)) + (1 if s[:1].lower()!=c[:1] else 0))
        best=min(sug[:6],key=sc)
        lim = 1
        if lev(c,best.lower())<=lim and ' ' not in best and '-' not in best and ocr_like(c,best.lower()):
            return pre+best+post, True
    return pre+core+post, False
def prefill(words):
    ws=[w for w in set(words) if w and w not in _cache and '\n' not in w]
    if not ws: return
    r=subprocess.run(['hunspell','-d','ru_RU','-a','-i','utf-8'],input='\n'.join('^'+w for w in ws)+'\n',capture_output=True,text=True,encoding='utf-8',env=env)
    blocks=r.stdout.split('\n\n')
    hdr=blocks[0].split('\n',1)
    blocks[0]=hdr[1] if len(hdr)>1 else ''
    blocks=[b for b in blocks]
    for w,b in zip(ws,blocks):
        line=b.strip().split('\n')[0] if b.strip() else ''
        if line[:1] in '*+-' : _cache[w]=(True,[])
        elif line.startswith('&'): _cache[w]=(False,[s.strip() for s in line.split(':',1)[1].split(',')])
        else: _cache[w]=(False,[])

VALID=set(); KNOWN=set()
def check_valid(cores):
    """fast spell check without suggestions (hunspell -l lists the misspelled ones)"""
    cs=[c for c in set(cores) if c and c not in KNOWN and '\n' not in c]
    if not cs: return
    r=subprocess.run(['hunspell','-d','ru_RU','-l','-i','utf-8'],input='\n'.join(cs)+'\n',capture_output=True,text=True,encoding='utf-8',env=env)
    bad=set(r.stdout.split())
    for c in cs:
        KNOWN.add(c)
        if c not in bad: VALID.add(c)
_hs_old=hs
def hs(w):
    if w in _cache: return _cache[w]
    if w in KNOWN and w in VALID: return (True,[])
    if w in KNOWN and SUGGEST_OFF: return (False,[])
    return _hs_old(w)
SUGGEST_OFF=False
