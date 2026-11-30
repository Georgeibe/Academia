"""Build data for the Russian->Greek composition exercises of Cherny, Part I.
In:  /tmp/ru/ex.json (tools/cherny/ru_extract.py), /tmp/ru/voc.json (tools/cherny/ru_vocab.py),
     tools/cherny/ru_keys.json (hand-made Greek keys: {lesson: {gr:[...], tg:[[form,lemma,parse,(optional)]...]}}),
     data/*.json, data/nouns.json
Out: data/cherny-ru.json  {lesson: {n, s:[ru...], voc:[[gr,ru,lemma]...], gl:[greek-exercise lemmas], key?:{gr,tg}}}
     data/forms.txt       lemma table + every form (texts + noun paradigms), for the composer's suggestions
"""
import json,glob,re,unicodedata as ud,collections,os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))
def ac(s): return ud.normalize('NFC',ud.normalize('NFD',s).replace('̀','́'))
def plain(s): return ''.join(c for c in ud.normalize('NFD',s) if not ud.combining(c))
cnt=collections.Counter(); lem={}
for f in sorted(glob.glob('data/*.json')):
    try: d=json.load(open(f))
    except Exception: continue
    if not isinstance(d,dict) or 'W' not in d: continue
    for w in d['W']:
        x=w[0]; L=d['L'][w[1]][0]
        if not x or not any(c.isalpha() for c in x): continue
        if x[0].isupper() and not L[:1].isupper(): x=x[0].lower()+x[1:]
        x=ac(x.strip('’\'᾽'))
        if plain(x)[-1:] in 'τπδθγφβλμ': continue      # elided forms
        cnt[x]+=1; lem.setdefault(x,L.rstrip('²'))
for l,v in json.load(open('data/nouns.json')).items():
    for x in (v[3] or '').split('|'):
        if x: x=ac(x); cnt[x]+=0; lem.setdefault(x,l)
keys=json.load(open('tools/cherny/ru_keys.json'))
for k in keys.values():
    for sent in k['tg']:
        for t in sent: cnt[t[0]]+=0; lem.setdefault(t[0],t[1])
forms=sorted(cnt,key=lambda x:-cnt[x])
LL=sorted({lem[x] for x in forms}); ix={l:i for i,l in enumerate(LL)}
open('data/forms.txt','w').write('|'.join(LL)+'\n'+'|'.join(f'{x},{ix[lem[x]]:x}' for x in forms))
# lesson data
EX={e['after']:e for e in json.load(open('/tmp/ru/ex.json'))}
FN={int(k):v for k,v in json.load(open('/tmp/ru/fn.json')).items()}
HDR=re.compile(r'(?<=[.!?»)])\s+(?:\d+-ое склонение|Прилагательн|Существительн|Местоимени|Глагол|Числительн|Наречи|Предлог|Сравнительн|Степени|Неправильн|Спряжени|Склонени|Основы|Имена|Причасти|Отложительн|Слитн|Плавн|Гортанн|Зубн|Средн|Перв|Втор|Трет)[^—]*$')
VOC={int(k):v for k,v in json.load(open('/tmp/ru/voc.json')).items()}
d=json.load(open('data/cherny-1.json'))
ART={'ὁ','ἡ','τό','οἱ','αἱ','τά'}
def head_lemma(gr,ru):
    m=re.match(r'^\(([^)]*[Ͱ-Ͽἀ-῿][^)]*)\)',ru)
    if m and re.match(r'^[^\s,]+$',m.group(1).strip()): return ac(m.group(1).strip())
    w=[x for x in re.split(r'[\s,]+',gr.replace('-','')) if x and x not in ART]
    if not w: return ''
    x=ac(w[0])
    if x in lem: return lem[x]
    for a,b in (('ᾶν','άω'),('ῆν','άω'),('εῖν','έω'),('οῦν','όω'),('ειν','ω'),('εσθαι','ομαι'),('ᾶσθαι','άομαι'),('εῖσθαι','έομαι'),('οῦσθαι','όομαι')):
        if x.endswith(a): y=x[:-len(a)]+b; return lem.get(y,y) if y in lem else y
    return x
out={}
for p in d['pages']:
    n=p[0]; e=EX.get(n)
    gl=sorted({d['L'][d['W'][i-1][1]][0].rstrip('²') for s in p[1] for i in range(s[2][0],s[2][1]+1)})
    rec={'gl':gl,'voc':[[g,r,head_lemma(g,r)] for g,r in VOC.get(n,[])]}
    if e: rec['n']=e['n']; rec['s']=[re.sub(r'\s*(\(См\. синт\.|Примечание\.|Смешанные примеры).*$','',HDR.sub('',x[1]).replace('страш* Так напечатаны в этой книге все стихи: ямбические триметры (см. Эт. § 141) и гексаметры (Эт. § 94). ны','страшны').replace('прот[…] ','против ')).strip() for x in e['s']]
    if FN.get(n): rec['fn']=[x for x in FN[n] if re.match(r'^(ὁ|ἡ|τὸ|τό|ὁ, ἡ)?\s*[Ͱ-Ͽἀ-῿]',x) and 4<len(x)<60 and not re.search(r'синт|Эт\.',x)]
    if rec.get('fn'): rec['fn']=[re.sub(r'ъ\b','',x.replace('ѣ','е').replace('і','и').replace('‐','')) for x in rec['fn']]
    if str(n) in keys: rec['key']=keys[str(n)]
    out[n]=rec
json.dump(out,open('data/cherny-ru.json','w'),ensure_ascii=False,separators=(',',':'))
print('forms',len(forms),'lessons',len(out),'with ru',sum('s' in v for v in out.values()))
