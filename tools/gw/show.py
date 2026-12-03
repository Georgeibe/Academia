#!/usr/bin/env python3
import json,sys,re
b,c=sys.argv[1],sys.argv[2]
d=json.load(open(f'tools/gw/raw/{b}.{c}.json'))
raw=' '.join(f'[§{k}] {v}' for k,v in d.items())
raw=re.sub(r'\((?:[GH6ἃ]\.|G\. ?\d)[^()]*\)','',raw)           # (G. 123; H. 456)
raw=re.sub(r'see G\.[^.;—]*[.;]?','',raw)
print(raw)
print('\n=== TEXT')
D=json.load(open(f'data/anabasis-{b}.json'))
p=next(x for x in D['pages'] if x[0]==int(c))
for vs,t,r in p[1]: print(vs,t)
