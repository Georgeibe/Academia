import json,sys
b,c=int(sys.argv[1]),int(sys.argv[2])
D=json.load(open(f'data/anabasis-{b}.json'));p=next(x for x in D['pages'] if x[0]==c)
for s in p[1]: print(s[0],s[1])
