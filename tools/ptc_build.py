"""Build data/ptc.json (participle meanings) from tools/ptc.tsv.
ptc.tsv lines: lemma|key|ru|en|ka; key = tense-voice, e.g. pres-act, aor-mid, perf-mid, fut-pass.
In the site the key is taken from the parse string ('… aorist middle participle')."""
import json
out={}; bad=[]
for n,l in enumerate(open('tools/ptc.tsv',encoding='utf8'),1):
    l=l.rstrip('\n')
    if not l.strip() or l.startswith('#'): continue
    f=l.split('|')
    if len(f)!=5 or '?' in f[4]: bad.append(n); continue
    out.setdefault(f[0],{})[f[1]]=f[2:]
json.dump(out,open('data/ptc.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
print(len(out),'verbs',sum(map(len,out.values())),'forms; bad lines:',bad)
