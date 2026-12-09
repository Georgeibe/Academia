# usage: look.py out.png "unit.sec:siteword" ...  -> crops of the aligned OCR location + site context
import pickle,sys,json,csv,unicodedata as U,re
from PIL import Image,ImageDraw,ImageFont
site,ocr,rows=pickle.load(open('/tmp/rs/w/al.pkl','rb'))
N=lambda s:U.normalize('NFC',U.normalize('NFD',s).replace('̀','́'))
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',24)
def ocr_index(i):
    for i1,i2,j1,j2 in rows:
        if i1<=i<i2: return j1+min(i-i1,max(j2-j1-1,0))
        if i<i1: break
    # in equal block: find offset
    prev=None
    for i1,i2,j1,j2 in rows:
        if i1>i: break
        prev=(i2,j2)
    return (prev[1]+(i-prev[0])) if prev else i
crops=[]
for spec in sys.argv[2:]:
    key,w=spec.split(':',1); u,s=map(int,key.split('.'))
    idx=[k for k,x in enumerate(site) if x[1]==u and x[2]==s and x[0]==N(w)]
    if not idx: crops.append((spec+' ??',None)); continue
    i=idx[0]; j=ocr_index(i); p=ocr[j][1]
    k=sum(1 for q in range(j) if ocr[q][1]==p)   # ordinal of token on page
    ctx=' '.join(x[0] for x in site[max(0,i-4):i+5])
    rws=[r for r in csv.DictReader(open(f'/tmp/rs/o/{p:03d}.tsv'),delimiter='\t',quoting=csv.QUOTE_NONE) if r['level']=='5' and re.search('[Ͱ-Ͽἀ-῿]',r['text'])]
    # approximate: tsv greek words in order ~ ocr tokens on page
    r=rws[min(k,len(rws)-1)] if rws else None
    im=Image.open(f'/tmp/rs/o/{p:03d}.png')
    x,y,h=int(r['left']),int(r['top']),max(int(r['height']),30)
    c=im.crop((0,max(0,y-int(h*2.2)),im.width,min(im.height,y+int(h*3.2))))
    crops.append((f'{spec}  p{p}  site: {ctx}',c))
W=1309; H=sum((c.height if c else 0)+34 for _,c in crops)
M=Image.new('L',(W,H),255); d=ImageDraw.Draw(M); y=0
for lab,c in crops:
    d.text((5,y+4),lab,fill=0,font=f); y+=34
    if c: M.paste(c,(0,y)); y+=c.height
M=M.resize((W*55//100,H*55//100)); M.save(sys.argv[1])
