import json,unicodedata as u,glob,re
def p(s): return ''.join(c for c in u.normalize('NFD',s) if not u.combining(c)).lower().replace('ς','σ')
G=set()
A='/home/claude/academia/data/'
X=json.load(open(A+'lexicon.json'))
for h in X['h']: G.add(p(h[0]))
G|=set(X['f'].keys())
for f in ['lsj','chdict']:
    G|=set(p(k) for k in json.load(open(A+f+'.json')))
for k,v in json.load(open(A+'nouns.json')).items():
    for x in v[3].split('|'):
        if x: G.add(p(x))
for l in open(A+'forms.txt',encoding='utf-8'):
    for x in re.split(r'[|\s,]+',l):
        if x: G.add(p(x))
G={g for g in G if g}
json.dump(sorted(G),open('/tmp/wvp/G.json','w'),ensure_ascii=False)
print(len(G))
