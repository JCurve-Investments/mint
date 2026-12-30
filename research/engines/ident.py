"""what can be known in time? skill of the best learner for each question. 0 = no better than always giving the base rate, 1 = perfect"""
from spec import *; import real,runw,matrix,cond
from sklearn.ensemble import HistGradientBoostingClassifier as GC
from sklearn.metrics import log_loss
def skill(X,y,Xt,yt,grp=None):
    m=GC(max_iter=80,learning_rate=.05,max_leaf_nodes=8,min_samples_leaf=300,l2_regularization=50.).fit(X,y); p=m.predict_proba(Xt); b=np.bincount(y,minlength=len(m.classes_))/len(y); e=1e-6
    ll=-np.log(p[np.arange(len(yt)),yt]+e); l0=-np.log(b[yt]+e); return 1-ll.mean()/l0.mean(),(p.argmax(1)==yt).mean(),np.bincount(yt).max()/len(yt)
O=[]
for a in('btc','gold'):
    A,B=matrix.load(a,1,('X','H')),matrix.load(a,2,('X','H')); d=np.arange(30,A['X'].shape[1]-70,37)
    for z in(0,20,60): f=lambda D:(D['X'][:,d].reshape(-1,D['X'].shape[2]),(D['H'][:,d+z].astype(int)+1).ravel()); X,y=f(A); Xt,yt=f(B); O.append((f'made-up {a}',f'hidden direction {"now" if z==0 else f"in {z} days"}',*skill(X,y,Xt,yt)))
y=real.panel(); tr=[[],[]]; Q=[[],[]]; when=[[],[]]
for i,(m,g) in enumerate(y.groupby('m')):
    c=g.sort_values('date').set_index('date').c.dropna(); c=c[c>0]; r=c.pct_change().abs(); c=c[(r<.5)|r.isna()]
    if len(c)<1500: continue
    W=real.daily(c); R,w,V=allspecs(W); X=runw.feats(W,w,R); t=cond.describe(c.values,63); t['ok']=1; j=i%2 if m!='GC=F' else 1
    tr[j].append(X[t.a.values]); Q[j].append(t); when[j].append(np.repeat(m,len(t)))
X0,X1=np.concatenate(tr[0]),np.concatenate(tr[1]); q0,q1=pd.concat(Q[0]),pd.concat(Q[1])
for dim in cond.DIM:
    if dim!='start': O.append(('421 real markets',f'{dim} of the coming quarter',*skill(X0,q0[dim].values,X1,q1[dim].values)))
T=pd.DataFrame(O,columns=['where','question','skill','right','base']); T.to_csv('out_ident.csv',index=False); print(T.round(3).to_string())
for a in('btc','gold'):
    D=matrix.load(a,2,('Y','H')); N=runw.SP(a); L=100*np.log1p(np.clip(D['Y'],-.95,None))*YR[a]; print(a,'log points a year inside a hidden phase'); print(pd.DataFrame({k:L[D['H']==v].mean(0) for k,v in(('falling',-1),('flat',0),('rising',1))},N).round(1).T.to_string())
