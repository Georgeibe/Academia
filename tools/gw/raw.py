import json,sys,re
b,c=sys.argv[1],sys.argv[2]
d=json.load(open(f'tools/gw/raw/{b}.{c}.json'))
raw=' '.join(f'[§{k}] {v}' for k,v in d.items())
raw=re.sub(r'\(\s*(?:[GHἃα6Ἢ]\.|G\.?\s?\d)[^()]*\)','',raw)
raw=re.sub(r'\(?(?:see |For [^.;]*?, see )G\. ?\d[^.;—)]*[;.)]?','',raw)
raw=re.sub(r'(?:See|see) (?:also )?the (?:Introd|Dict)[^.]*\.','',raw)
raw=re.sub(r'(?<=[.—]) ?[A-Z][^.?—]{3,120}\?','',raw)  # questions
raw=re.sub(r'\s+',' ',raw)
print(raw)
