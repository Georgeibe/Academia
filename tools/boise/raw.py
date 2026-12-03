import json,sys,re
b,c=sys.argv[1],sys.argv[2]
d=json.load(open(f'tools/boise/raw/{b}.{c}.json'))
raw=' '.join(f'[§{k}] {v}' for k,v in d.items())
raw=re.sub(r'\(\s*(?:K|H|Kühn|Kiihn|Kuhn|Had|Hadl|Mt|Matth|Cr|Curt|G)\.[^()]*\)','',raw)
raw=re.sub(r'(\d)\s?,\s?(\d{1,2})\s?,\s?(\d{1,2})',r'\1.\2.\3',raw)
raw=re.sub(r'\s+',' ',raw)
print(raw)
