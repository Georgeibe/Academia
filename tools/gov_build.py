"""Build data/gov.json (verb government) from tools/gov.tsv.
gov.tsv lines: lemma|code|ru|en|ka|form|example|ref|hash   (form, example, ref, hash may be empty)
codes: 0 (no object) g d a aa ag ad ai di gi i p ap dp gp dg nd (nominative subject + dative).  Example = a short Greek quote from our texts
(found via the GLAUx treebank and checked by hand), ref = 'Anab. 1.3.5', hash = page anchor on the site."""
import json
CODES={'0','g','d','a','aa','ag','ad','ai','di','gi','i','p','ap','dp','gp','dg','nd'}
out={}; bad=[]; nex=0
for n,l in enumerate(open('tools/gov.tsv',encoding='utf8'),1):
    l=l.rstrip('\n')
    if not l.strip() or l.startswith('#'): continue
    f=l.split('|')
    if len(f) not in (5,6,9) or f[1] not in CODES: bad.append((n,l)); continue
    f+=['']*(9-len(f))
    row=f[1:6]
    if f[6]: row+= [f[6],f[7],f[8]]; nex+=1
    out.setdefault(f[0],[]).append(row)
json.dump(out,open('data/gov.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
print(len(out),'lemmas',sum(map(len,out.values())),'lines,',nex,'with examples; bad:',bad)
