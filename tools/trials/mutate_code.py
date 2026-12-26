"""Changes made on purpose in tools/infinitives_pack.py: does tools/test_infinitives.py notice them? usage: mutate_code.py CLONE — a clone of the repository of its own, never the working copy"""
import subprocess,sys
R=sys.argv[1]; P='tools/infinitives_pack.py'
M=[(P,'like: no trimming',"while len(o) > n // 4:","while False:"),
(P,'like: twins need not be alike',"if best[0] > 1.3: continue","if best[0] > 99: continue"),
(P,'fakes: nci after will allowed again',"or code == 'nci' and k not in NEAR",""),
(P,'fakes: PERSON filter off',"if code == 'aci' and k in PERSON:","if False:"),
(P,'fakes: words across a sentence stop allowed'," and not re.search('[.;·!]', gap(x, D, *sorted((j, i))))]","]"),
(P,'settled: false key ignored',"or not q and x.get('fk') and x['fk'][0] in m",""),
(P,'verdicts: false always held',"O[r, 'false'] = {i: v not in a[i]['m'] or","O[r, 'false'] = {i: True or"),
(P,'verdicts: wrong always held',"O[r, 'wrong'] = {i: 'aci' in a[i]['m'] and","O[r, 'wrong'] = {i: True or")]
for f,n,a,b in M:
    p=f'{R}/{f}';s=open(p).read()
    if s.count(a)!=1: print('NOTFOUND',s.count(a),n);continue
    open(p,'w').write(s.replace(a,b)); r=subprocess.run([sys.executable,'tools/test_infinitives.py'],cwd=R,capture_output=True,text=True); open(p,'w').write(s)
    print('caught' if r.returncode else 'MISSED',n,'|',(r.stdout.strip().split('\n') or [''])[0][:160],flush=True)
