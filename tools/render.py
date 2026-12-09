import subprocess,os
from PIL import Image,ImageOps
for p in range(1,441):
    o=f'/home/claude/academia/data/goodwin/{p}.webp'
    if os.path.exists(o): continue
    subprocess.run(['pdftoppm','-r','170','-gray','-f',str(p),'-l',str(p),'-png','/tmp/gw/g79o.pdf','/tmp/gw/img/r'])
    f=[x for x in os.listdir('/tmp/gw/img') if x.startswith('r-')][0]
    im=Image.open('/tmp/gw/img/'+f); ImageOps.autocontrast(im,cutoff=1).save(o,quality=45); os.remove('/tmp/gw/img/'+f)
