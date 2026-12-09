import json,html
T=json.load(open('/tmp/ro/tagged.json'))
out=['<?xml version="1.0" encoding="UTF-8"?>','<text>'];i=0
for n,title,P in T['ro']:
    for sn,toks in P:
        for f,l,t in toks:
            i+=1
            if t=='punct' or t is None: l,t=f,'u--------'
            out.append(f'<word id="{i}" form="{html.escape(f)}" lemma="{html.escape(l)}" postag="{t}" div_section="1.{n}.{sn}"/>')
out.append('</text>')
open('/tmp/ro/rouse.xml','w').write('\n'.join(out))
