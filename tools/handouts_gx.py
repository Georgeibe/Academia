"""Helper for finding real examples in the GLAUx treebank (/tmp/gt/glaux/xml).
Usage (python3, sys.path.insert(0,'/tmp/ho')):
  import gx
  gx.files(author='Lysias')            -> list of (fid, author, title)
  for fid,words in gx.sentences(fid):   words = list of dicts: id, form, lemma, postag, head, relation, div_* attrs
  gx.text(words)                        -> sentence text with normal spacing
  gx.ref(fid, words_or_word)            -> e.g. 'Lys. 1.6', 'Pl. Apol. 21a', 'Xen. Anab. 1.2.3', 'Thuc. 1.22.1'
  gx.anchor(fid, word)                  -> site anchor ('anabasis-1-2', 'apology-21', ...) or None if the text is not on the site
postag (9 chars): pos, person, number, tense, mood, voice, gender, case, degree
 pos: n noun, v verb, a adj, l article, p pronoun, d adverb, r prep, c conj, g particle
 tense p i r l t f a; mood i s o n m p; voice a m p e(mid/pass); case n g d a v
relation: SBJ OBJ PRED ATR ADV AuxP AuxC COORD APOS PNOM ATV/AtvV OCOMP ...; head = id of governing word ('0' root)
"""
import re, xml.etree.ElementTree as ET, functools
X='/tmp/gt/glaux/xml/'
META={}
for ln in open('/tmp/gt/glaux/metadata.txt',encoding='utf8').read().split('\n')[1:]:
    c=ln.split('\t')
    if len(c)>5: META[c[1]]=(c[4],c[5])
import os
def files(author=None):
    out=[]
    for f in sorted(os.listdir(X)):
        fid=f[:-4]
        if fid in META and (author is None or META[fid][0]==author): out.append((fid,)+META[fid])
    return out
@functools.lru_cache(maxsize=8)
def _load(fid):
    root=ET.parse(X+fid+'.xml').getroot(); res=[]
    for s in root.iter('sentence'):
        res.append((fid,[dict(w.attrib) for w in s.iter('word')]))
    return res
def sentences(fid): return _load(fid)
def text(words):
    s=' '.join(w['form'] for w in words)
    s=re.sub(r'\s+([,.;·:!?\)\]’])',r'\1',s); s=re.sub(r'([\(\[])\s+',r'\1',s)
    return s.replace(' ’','’')
AB={'Xenophon':'Xen.','Plato':'Pl.','Lysias':'Lys.','Thucydides':'Thuc.','Herodotus':'Hdt.','Demosthenes':'Dem.','Isocrates':'Isoc.','Pseudo-Xenophon':'[Xen.]'}
TI={'0032-006':'Anab.','0032-007':'Cyr.','0032-002':'Mem.','0032-003':'Oec.','0032-004':'Symp.','0032-005':'Apol.','0032-001':'Hell.','0059-002':'Apol.'}
def ref(fid,w):
    if isinstance(w,list): w=w[0]
    a,t=META.get(fid,('?','?'))
    if a=='Plato' or 'div_stephanus_section' in w:
        sec=w.get('div_stephanus_section','?'); bk=w.get('div_book')
        return f"Pl. {TI.get(fid,t)} {bk+'.' if bk and fid!='0059-002' else ''}{sec}"
    sec=w.get('div_section') or '.'.join(v for k,v in w.items() if k.startswith('div_'))
    if a=='Isocrates':
        n={'0010-027':'Ep. 2','0010-030':'Ep. 3'}.get(fid) or ISO.get(t,'?'); return f"Isoc. Ep. {sec}" if n.startswith('Ep.') else f"Isoc. {n}.{sec}"
    if a in('Lysias','Demosthenes'): return f"{AB[a]} {int(fid.split('-')[1])}.{sec}"
    if a in('Thucydides','Herodotus'): return f"{AB[a]} {sec}"
    return f"{AB.get(a,a)} {TI.get(fid,t)} {sec}"
ISO={'Ad Demonicum':'1','Ad Nicoclem':'2','Nicocles':'3','Panegyricus':'4','Philippus':'5','Archidamus':'6','Areopagiticus':'7','De pace':'8','Evagoras':'9','Helenae encomium':'10','Busiris':'11','Panathenaicus':'12','In sophistas':'13','Plataicus':'14','Antidosis':'15','De bigis':'16','Trapeziticus':'17','In Callimachum':'18','Aegineticus':'19','In Lochitem':'20','In Euthynum':'21','Ad Dionysium':'Ep. 1','Ad filios Jasonis':'Ep. 6','Ad Archidamum':'Ep. 9','Ad reges Mytilenaeos':'Ep. 8','Ad Timotheum':'Ep. 7','Ad Alexandrum':'Ep. 5','Ad Antipatrum':'Ep. 4'}
SITE={'0032-006':'anabasis','0032-007':'cyropaedia','0032-002':'memorabilia'}
def anchor(fid,w):
    if isinstance(w,list): w=w[0]
    sec=w.get('div_section','')
    if fid=='0059-002': return 'apology-'+w.get('div_page','')
    if fid in SITE:
        p=sec.split('.'); return f"{SITE[fid]}-{p[0]}-{p[1]}"
    if fid=='0032-003': return 'oeconomicus-'+sec.split('.')[0]
    if fid=='0032-004': return 'symposium-'+sec.split('.')[0]
    if fid=='0032-005': return 'xapology-1'
    return None
