import json,re
U=json.load(open('/tmp/ro/units.json'))
F=[l.rstrip('\n').split('\t') for l in open('/tmp/ro/fix.tsv') if '\t' in l]
def q(t):
    t=t.replace('\\"','"').replace('“','"').replace('”','"')
    out=''
    for i,ch in enumerate(t):
        if ch=='"':
            prev=t[i-1] if i else ' '; nxt=t[i+1] if i+1<len(t) else ' '
            if (prev.isspace() or prev in '(/—·:') and not nxt.isspace(): out+='«'
            else: out+='»'
        else: out+=ch
    return out
T={'ro':[]};bad=0
for i,u in enumerate(U,1):
    secs=[]
    for j,(sp,t) in enumerate(u['secs'],1):
        t=q(t)
        for a,b in F: t=t.replace(a,b)
        secs.append([j,t,sp])
    T['ro'].append([i,u['label']+'. '+u['title'],secs])
json.dump(T,open('/tmp/ro/text.json','w'),ensure_ascii=False)
S=[s[1] for u in T['ro'] for s in u[2]]
print(sum(1 for s in S if '"' in s), sum(s.count('«') for s in S), sum(s.count('»') for s in S))
