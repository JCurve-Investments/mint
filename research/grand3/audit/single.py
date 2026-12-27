"""One income alone, as MINT would use the learner: unit daily swing, history of `h` years, then 5 years. Share of income kept while it lives; days to stop after it dies; how likely must death be."""
import numpy as np,json
from scipy.stats import norm
from attack import cusb
R=np.random.default_rng(11);Y=365;n=4000
def bay(x,D,bel=.95,p=.1,q=.1):
    T,k=x.shape;v=x[:D].var(0);mu=np.zeros(k);P=v*p*p;Q=v*q*q/Y;A=np.zeros((T,k),bool);z=norm.ppf(bel)
    for t in range(T): A[t]=mu/np.sqrt(P)>z;P=P+Q;K=P/(P+v);mu=mu+K*(x[t]-mu);P=(1-K)*P
    return A
def kill(x,D):
    T,k=x.shape;m0=np.maximum(x[:D].mean(0)*.5,1e-9);sg=x[:D].std(0);grid=np.round(np.linspace(0,.3,31),3);b=np.interp(m0/sg,grid,[cusb(q) if q>0 else cusb(.001) for q in grid]);s=np.zeros(k);on=np.ones(k,bool);A=np.zeros((T,k),bool);A[:D]=True
    for t in range(D,T): on&=s<b;A[t]=on;s=np.maximum(0,s+(m0/2-x[t])/sg)
    return A
def dd(x,D,X=1.0):   # stop after a fall of X yearly swings (10% at a 10% swing), back when the last 90 days are up
    T,k=x.shape;c=np.vstack([np.zeros((1,k)),np.cumsum(x,0)])/np.sqrt(Y);pk=c[D].copy();on=np.ones(k,bool);tr=np.zeros(k);A=np.ones((T,k),bool)
    for t in range(D,T):
        pk=np.where(on,np.maximum(pk,c[t]),pk);off=on&(pk-c[t]>X);tr=np.where(off,t,tr);on=on&~off;bk=~on&(t-tr>=90)&(c[t]-c[max(t-90,0)]>0);pk=np.where(bk,c[t],pk);on=on|bk;A[t]=on
    return A
def mean180(x,D,L=180): T,k=x.shape;c=np.vstack([np.zeros((1,k)),np.cumsum(x,0)]);A=np.ones((T,k),bool);A[L:]=(c[L:T]-c[:T-L])>0;return A
RU={'BAYES 95%':bay,'BAYES 80%':lambda x,D:bay(x,D,.8),'BAYES 50%':lambda x,D:bay(x,D,.5),'CUSUM, for good':kill,'fall of 1 swing, back after 90 good days':dd,'mean of 180 days above 0':mean180}
O={}
for h in (2,5):
    D=h*Y
    for S in (.5,1,1.5,2,3,5):
        x=R.standard_normal((D+3*Y,n))+S/np.sqrt(Y);dead=x.copy();dead[D:]-=S/np.sqrt(Y);r={}
        for k,f in RU.items():
            a=f(x,D)[D:];b=f(dead,D)[D:]
            keep=a.mean();on=b[:Y].mean(),b[Y:].mean();first=np.where((~b).any(0),(~b).argmax(0),3*Y)
            r[k]=dict(kept=round(float(keep),2),dead_on_year1=round(float(on[0]),2),dead_on_years2_3=round(float(on[1]),2),days_to_stop=int(np.median(first)))
        O[f'history {h}y Sharpe {S}']=r;print(h,S,json.dumps(r),flush=True)
# break-even: yearly chance of death lam, horizon 5 y; dead income returns -L (in Sharpe units). gain of rule = alive part (keep-1)*S + dead part L*(1-on)
be={}
for S in (.5,1,2,3):
    for L in (0,.25,.5,1,2):
        for k in RU:
            r=O[f'history 5y Sharpe {S}'][k]
            def g(lam):
                H=5;t=np.linspace(0,H,501);al=np.exp(-lam*t).mean();return al*(r['kept']-1)*S+(1-al)*L*(1-.35*r['dead_on_year1']-.65*r['dead_on_years2_3'])
            ls=np.linspace(0,3,3001);v=np.array([g(l) for l in ls]);i=np.flatnonzero(v>0);be[f'S {S}, dead income loses {L}: {k}']=None if len(i)==0 else round(float(1-np.exp(-ls[i[0]])),2)
O['yearly chance of death needed']=be
json.dump(O,open('out/single.json','w'),indent=1)
for S in (.5,1,2,3):
    for L in (0,.5,1,2): print(S,L,{k:be[f'S {S}, dead income loses {L}: {k}'] for k in RU})
