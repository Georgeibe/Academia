import glob
R='/home/claude/georgeibe/academia'
base=open('/tmp/ho/token_fixes_base.tsv',encoding='utf8').read().rstrip('\n').split('\n')
hdr=[l for l in base if l.startswith('#')]; rows={}
def add(l):
    q=l.split('|')
    if len(q)==5: rows[(q[0],q[1],q[2])]=l
for l in base:
    if not l.startswith('#') and l.strip(): add(l)
for f in sorted(glob.glob(R+'/wip/review/*.fix.tsv')):
    for l in open(f,encoding='utf8'):
        l=l.rstrip('\n')
        if l and not l.startswith('#'): add(l)
open(R+'/tools/handouts_token_fixes.tsv','w',encoding='utf8').write('\n'.join(hdr+[rows[k] for k in sorted(rows,key=lambda k:(k[0],int(k[1]),k[2]))])+'\n')
print('token fixes:',len(rows))
