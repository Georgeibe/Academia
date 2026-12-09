import re,json,unicodedata as U
N=lambda s:U.normalize('NFC',s)
L=open('/tmp/rouse/src/rouse_corrected.md').read().split('\n')
units=[];cur=None;app=False;dropped=[]
def head(label,title):
    global cur
    cur={'label':label,'title':title,'secs':[],'app':app}; units.append(cur)
for ln in L:
    s=re.sub(r'^(>\s*)+','',ln.strip()).strip()
    if not s: continue
    if s.startswith('[^'): continue
    if 'APPENDIX' in s: app=True; continue
    m=re.match(r'^#+\s*\*\*(.+?)\*\*\s*$',s)
    if m:
        t=m.group(1).strip()
        if t in('PREFACE',) or 'PRELIMINARY' in t: cur=None; continue
        mm=re.match(r'^([IVXΙ]+[.\-IVXΙ]*\s*[α-ω]?)\.?\s+(.*)$',t)
        lab,tit=(mm.group(1),mm.group(2)) if mm else ('',t)
        lab=lab.replace('Ι','I').strip(' .'); head(lab,tit); continue
    m=re.match(r'^\*\*([IVXΙ]+\s*[α-ω]?)\.\s+([^*]+)\*\*$',s)
    if m and cur is not None and not app:
        head(m.group(1).replace('Ι','I').strip(),m.group(2).strip()); continue
    m=re.match(r'^\*\*(\d+)\.\s+([^*]+)\*\*$',s)
    if m and (cur is not None or app):
        head(('App. ' if app else '')+m.group(1),m.group(2).strip()); continue
    if cur is None: continue
    if re.match(r'^\*\*[^a-zα-ωά-ώἀ-ῷ*]+\*\*$',s) and not re.match(r'^\*\*[^*]{1,4}\.\*\*$',s): dropped.append(s); continue
    t=re.sub(r'\[\^\d+\]','',s)
    sp=''
    m=re.match(r'^\*\*([^*]{1,6}\.)\*\*\s*(.*)$',t)
    if m: sp,t=m.group(1),m.group(2)
    t=t.replace('**','').replace('*','')
    t=t.replace("'",'’').replace('᾽','’').replace('ʼ','’')
    t=re.sub(r'\s+',' ',N(t)).strip()
    cur['secs'].append([sp,t])
# merge verse lines: a section without final punctuation followed by another -> join with ' / '
for u in units:
    out=[]
    for sp,t in u['secs']:
        if out and not out[-1][0] and not sp and not re.search(r'[.;·!»"”;)]$',out[-1][1]) and len(out[-1][1])<400:
            out[-1][1]+=' / '+t
        else: out.append([sp,t])
    u['secs']=out
units=[u for u in units if u['secs']]
json.dump(units,open('/tmp/ro/units.json','w'),ensure_ascii=False,indent=0)
print(len(units),sum(len(u['secs']) for u in units),len(dropped),dropped[:10])
for u in units: print(u['label'],'|',u['title'],len(u['secs']))
