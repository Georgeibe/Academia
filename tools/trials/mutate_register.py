"""Changes made on purpose in the register, the evidence and the data of the Charmides and the Meno (review of 26 December 2026): does tools/infinitives.py notice them? usage: mutate_register.py CLONE — a clone of the repository of its own, never the working copy"""
import json,os,subprocess,sys,copy
R=sys.argv[1];sys.path.insert(0,R+'/tools');import infinitives as inf
ST=R+'/tools/stages/';CM=ST+'infinitives_charmides_meno/'
rd=lambda p:open(p,encoding='utf8').read()
def run(name,edits):
    old={p:rd(p) for p,_ in edits}
    try:
        for p,f in edits:
            n=f(rd(p))
            if n==rd(p): print('NOCHANGE',name);return
            open(p,'w',encoding='utf8').write(n)
        r=subprocess.run([sys.executable,R+'/tools/infinitives.py'],capture_output=True,text=True); out=(r.stdout.strip().split('\n') or [''])[0] if r.returncode else ''
        print('caught ' if r.returncode else 'MISSED ',name,'|',(out or r.stderr.strip().split('\n')[-1])[:130],flush=True)
    finally:
        for p,t in old.items(): open(p,'w',encoding='utf8').write(t)
def J(t,fn):
    p=f'{R}/data/{t}.json'
    def f(s): d=json.loads(s);fn(d);return json.dumps(d,ensure_ascii=False,separators=(',',':'))
    return p,f
REG=R+'/tools/infinitives.tsv'
def reg(pred,fn):
    def f(s):
        o=[];done=False
        for l in s.split('\n'):
            r=l.split('\t')
            if not done and len(r)==12 and r[0] in('charmides','meno') and pred(r): done=True;r=fn(r[:]); 
            if r is not None:o.append('\t'.join(r))
        return '\n'.join(o)
    return REG,f
def setc(k,v):
    def g(r): r[k]=v(r[k]) if callable(v) else v; return r
    return g
def mk(d,q): return next(c for c in d['C'] if c[1]==q)
ANS=CM+'r1p1.ans.tsv'
import hashlib
def rehash(rel,fn):  # change answer file and its hash together
    p=CM+rel; new=fn(rd(p)); h=hashlib.sha256(new.encode()).hexdigest()[:12]; o=hashlib.sha256(rd(p).encode()).hexdigest()[:12]
    return [(p,lambda s:new),(ST+'infinitives_books.tsv',lambda s:s.replace(o,h))]
def col(pred,k,v):
    def f(s):
        L=s.split('\n')
        for n,l in enumerate(L):
            r=l.split('\t')
            if len(r)>6 and pred(r): r[k]=v;L[n]='\t'.join(r);break
        return '\n'.join(L)
    return f
M=[
('data: aci removed',[J('meno',lambda d:d['C'].remove(mk(d,'aci')))]),
('data: aci->nci',[J('meno',lambda d:mk(d,'aci').__setitem__(1,'nci'))]),
('data: words lose first',[J('charmides',lambda d:next(c for c in d['C'] if c[1]=='aci' and len(c[2])>1)[2].pop(0))]),
('data: governor emptied',[J('charmides',lambda d:mk(d,'aci')[3].clear())]),
('data: governor moved +1',[J('charmides',lambda d:mk(d,'nci')[3].__setitem__(0,mk(d,'nci')[3][0]+1))]),
('data: extra aci',[J('meno',lambda d:d['C'].append([next(i for i,w in enumerate(d['W']) if w[2] is not None and 'infinitive' in d['P'][w[2]][0] and not any(c[0]==i for c in d['C'])),'aci',[5],[6]]))]),
('data: duplicate mark',[J('meno',lambda d:d['C'].append(copy.deepcopy(mk(d,'aci'))))]),
('data: member S->o of aci word',[J('charmides',lambda d:(lambda j:d.__setitem__('R',d['R'][:j]+'o'+d['R'][j+1:]))(next(j for c in d['C'] if c[1]=='aci' for j in c[2] if d['R'][j]=='S')))]),
('data: CP loses item',[J('meno',lambda d:d['CP'].pop())]),
('data: new infinitive card (parse changed)',[J('meno',lambda d:d['W'][10].__setitem__(2,next(k for k,p in enumerate(d['P']) if 'infinitive' in p[0])))]),
('data: infinitive card lost',[J('meno',lambda d:next(w for w in d['W'] if w[2] is not None and 'infinitive' in d['P'][w[2]][0]).__setitem__(2,None))]),
('register: line removed',[reg(lambda r:1,lambda r:None)]),
('register: line doubled',[(REG,lambda s:s+next(l for l in s.split('\n') if l.startswith('meno\t'))+'\n')]),
('register: function changed (unmarked)',[reg(lambda r:r[4]=='C' and r[7]=='no mark',setc(4,'S'))]),
('register: subject changed (unmarked)',[reg(lambda r:r[5]=='same' and r[7]=='no mark',setc(5,'ctx'))]),
('register: governor changed',[reg(lambda r:r[7]=='no mark' and r[6]!='-',setc(6,'-'))]),
('register: status marked before->added',[reg(lambda r:r[7]=='marked before',setc(7,'added'))]),
('register: status added->marked before',[reg(lambda r:r[7]=='added',setc(7,'marked before'))]),
('register: open->no mark',[reg(lambda r:r[7]=='open',setc(7,'no mark'))]),
('register: open->no mark, note emptied',[reg(lambda r:r[7]=='open',lambda r:r[:7]+['no mark']+r[8:11]+[''])]),
('register: taken out->no mark',[reg(lambda r:r[7]=='taken out',setc(7,'no mark'))]),
('register: note of the third lost',[reg(lambda r:r[10] and r[11] and r[7]!='open',setc(11,''))]),
('register: reader column',[reg(lambda r:r[10],setc(10,''))]),
('answers: changed, hash not',[(ANS,col(lambda r:r[1]=='-',2,'E'))]),
('answers: function changed WITH hash',rehash('r1p1.ans.tsv',col(lambda r:r[1]=='-' and r[2]=='C',2,'E'))),
('answers: words of aci changed WITH hash, mark governed by third or not',rehash('r1p1.ans.tsv',col(lambda r:r[1]=='aci' and len(r[4])>3,4,'1'))),
('answers: governor changed WITH hash',rehash('r1p1.ans.tsv',col(lambda r:r[1]=='-',5,'3'))),
('answers: a line deleted WITH hash',rehash('r1p1.ans.tsv',lambda s:'\n'.join(s.split('\n')[1:]))),
('answers: sure 1->0 WITH hash, two readers, no third',rehash('r1p1.ans.tsv',col(lambda r:r[0]=='charmides.153.2.41',6,'0'))),
('answers: words of reader 1 changed at an unmarked infinitive WITH hash',rehash('r1p1.ans.tsv',col(lambda r:r[1]=='-',4,'4'))),
('answers: words of the third emptied WITH hash',rehash('third.ans.tsv',col(lambda r:r[1]=='aci',4,'-'))),
('third: sure 1->0 WITH hash',rehash('third.ans.tsv',col(lambda r:r[1]=='-',6,'0'))),
('third file: hash line only removed',[(ST+'infinitives_books.tsv',lambda s:'\n'.join(l for l in s.split('\n') if 'charmides_meno/third.ans' not in l))]),
('books: charmides book line removed',[(ST+'infinitives_books.tsv',lambda s:'\n'.join(l for l in s.split('\n') if not l.startswith('book\tcharmides')))]),
('controls_third: a planted id removed WITH hash',rehash('controls_third.json',lambda s:s.replace('"meno.77.2.39", ',''))),
('controls_third: a REAL disputed id added as planted WITH hash',rehash('controls_third.json',lambda s:s.replace('"meno.77.2.39"','"meno.77.2.39", "charmides.155.4.40"'))),
('controls.json: false list emptied WITH hash',rehash('controls.json',lambda s:json.dumps({**json.loads(s),'1':{**json.loads(s)['1'],'false':{}}},ensure_ascii=False))),
('decide.tsv emptied WITH hash',rehash('decide.tsv',lambda s:'\n')),
('open.tsv: reading reworded/line lost WITH hash',rehash('open.tsv',lambda s:'\n'.join(s.split('\n')[1:]))),
('decisions: An 1.3.19 line removed',[(ST+'infinitives_decisions.tsv',lambda s:'\n'.join(l for l in s.split('\n') if not l.startswith('anabasis-1\t3.19\tἀξιοῦν')))]),
('decisions: reason emptied',[(ST+'infinitives_decisions.tsv',lambda s:s.replace('ἀπαγγεῖλαι\tgovernor\t-\tδοκεῖ@3.18\tboth readers name the word in their notes; the sheet had no numbers for words beyond the cut of the section','ἀπαγγεῖλαι\tgovernor\t-\tδοκεῖ@3.18\tx'))]),
('decisions: idle extra line',[(ST+'infinitives_decisions.tsv',lambda s:s.rstrip('\n')+'\nmeno\t71.5\tποιεῖν\tgovernor\tx\ty\ta reason that is long enough\n')]),
('words: charmides exception removed',[(ST+'infinitives_words.tsv',lambda s:'\n'.join(l for l in s.split('\n') if not l.startswith('charmides')))]),
('open_readings: meno 80.1 removed',[(R+'/tools/open_readings.tsv',lambda s:'\n'.join(l for l in s.split('\n') if not l.startswith('meno 80.1')))]),
('open_readings: two readings swapped for one (both same text)',[(R+'/tools/open_readings.tsv',lambda s:'\n'.join('\t'.join([*r[:5],r[4],*r[6:]]) if (r:=l.split('\t'))[0]=='meno 80.1' else l for l in s.split('\n')))]),
('open_readings: says mark certain, register open',[(R+'/tools/open_readings.tsv',lambda s:'\n'.join(l.replace('no infinitive mark','mark aci, certain') if l.startswith('meno 80.1') else l for l in s.split('\n')))]),
]
if __name__=='__main__':
    for m in M: run(*m)
