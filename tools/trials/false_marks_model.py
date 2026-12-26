"""Can a model tell the planted marks from the true ones by technical traits alone (no word, no form of the Greek)? Trained on some texts, tried on the others. Needs scikit-learn. usage: false_marks_model.py REPOSITORY TEXT[,TEXT] TEXT[,TEXT] …"""
import sys,json,collections,math,random; sys.path.insert(0,sys.argv[1]+'/tools'); import infinitives as inf, infinitives_pack as pk
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction import DictVectorizer
from sklearn.metrics import roc_auc_score
sets=[s.split(',') for s in sys.argv[2:]]; X=[];Y=[];G=[];C=[];ID=[]
for n,texts in enumerate(sets):
    I=pk.inventory(texts); D={t:inf.data(t) for t in texts}; packs=max(1,round(len(I)/110)); K,_=pk.controls(I,D,packs); by={x['id']:x for x in I}
    def feat(x,w,g):
        t=pk.traits(x,D,w,g); i=x['i']; f={k:str(v) for k,v in t.items()}; f['nw']=len(w); f['dmin']=min([abs(j-i) for j in w] or [0]); f['dmax']=max([abs(j-i) for j in w] or [0]); f['dg']=(g[0]-i) if g else 0; f['span']=max(w)-min(w) if w else 0; f['pos']=(i-pk.inf_sec(x)[0])/max(1,len(pk.inf_sec(x))); f['wg']=abs(w[0]-g[0]) if w and g else 0; f['cont']=int(bool(w) and max(w)-min(w)+1==len(w))
        for a in list(f):
            if a in('nw','dmin','dmax','dg','span','wg'): f[a+'c']=str(max(-12,min(12,f[a])))
        return f
    fk={i for r in (1,2) for i in K[r]['false']}; wr={i for r in(1,2) for i in K[r]['wrong']}
    for x in I:
        if x['id'] in fk: X.append(feat(x,x['fk'][1],x['fk'][2]));Y.append(1);C.append(x['fk'][0]);G.append(n);ID.append(x['id'])
        elif x['id'] in wr: X.append(feat(x,x['fk'][1],x['fk'][2]));Y.append(1);C.append('wrong');G.append(n);ID.append(x['id'])
        if x['cls']=='M':
            for c in x['marks']:
                if c[1] in('aci','nci'): X.append(feat(x,c[2],c[3]));Y.append(0);C.append(c[1]);G.append(n);ID.append(x['id'])
for code in('aci','nci'):
    ix=[i for i in range(len(X)) if C[i]==code or code=='aci' and C[i]=='wrong']; pr={}
    for g in range(len(sets)):
        tr=[i for i in ix if G[i]!=g]; te=[i for i in ix if G[i]==g]
        if sum(Y[i] for i in te)<2 or sum(Y[i] for i in tr)<4: continue
        v=DictVectorizer(); A=v.fit_transform([X[i] for i in tr]); B=v.transform([X[i] for i in te]); y=[Y[i] for i in tr]
        for m,cl in (('logistic',LogisticRegression(C=.3,max_iter=3000,class_weight='balanced')),('forest',RandomForestClassifier(400,min_samples_leaf=3,class_weight='balanced',random_state=1))):
            cl.fit(A,y); p=cl.predict_proba(B)[:,1]
            for i,q in zip(te,p): pr.setdefault(m,{})[i]=q
    for m,P in pr.items():
        k=list(P); y=[Y[i] for i in k]; n=sum(y); top=sorted(k,key=lambda i:-P[i])[:n]; rnd=random.Random(1); a=roc_auc_score(y,[P[i] for i in k]); sh=[]
        for _ in range(500): z=y[:]; rnd.shuffle(z); sh.append(roc_auc_score(z,[P[i] for i in k]))
        sh.sort(); print(code,m,'planted',n,'of',len(k),'AUC',round(a,2),'chance 95% up to',round(sh[475],2),'| best n guesses hit',sum(Y[i] for i in top),'share',round(sum(Y[i] for i in top)/n,2),'base',round(n/len(k),2))
if __import__('os').environ.get('WHY'):
    for code in('aci','nci'):
        ix=[i for i in range(len(X)) if C[i]==code]; q=collections.defaultdict(lambda:[0,0])
        for i in ix:
            for k,v in X[i].items():
                if isinstance(v,str): q[k,v][Y[i]]+=1
        n1=sum(Y[i] for i in ix); n0=len(ix)-n1; r=sorted(((b/n1-a/n0,k,round(b/n1,2),round(a/n0,2)) for k,(a,b) in q.items()),key=lambda z:-abs(z[0]))[:14]; print(code,n1,n0,[(k,b,a) for _,k,b,a in r])
