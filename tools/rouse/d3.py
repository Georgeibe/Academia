import json,re,unicodedata as U,difflib,pickle,sys
exec(open('/tmp/rs/w/diff.py').read().split("a=[x[0] for x in site]")[0])
a=[x[0] for x in site]; b=[x[0] for x in ocr]
sm=difflib.SequenceMatcher(None,a,b,autojunk=False)
rows=[]
for op,i1,i2,j1,j2 in sm.get_opcodes():
    if op=='equal': continue
    rows.append((i1,i2,j1,j2))
pickle.dump((site,ocr,rows),open('/tmp/rs/w/al.pkl','wb'))
