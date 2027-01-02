"""After the look: the main number again by other code of mine (rebuild of the clue from the saved hourly files, plain regression, Newey-West errors)."""
import sys; sys.path.insert(0,'/home/user/mint/research/solve/tape')
import numpy as np,pandas as pd; from tab import hours; from scipy.stats import rankdata
a=hours('BTCUSDT'); day=a['h']//24; u=np.unique(day); N={};Q={}
for d in u: m=day==d; N[d]=a['n'][m].sum((0,1)).astype(float); Q[d]=a['q'][m].astype(float).sum(0)
z0,z1=[int(pd.Timestamp(t).timestamp()//86400) for t in('2022-07-08','2023-03-21')]; good=[d for d in u if not z0<=d<=z1]; R={}
for d in good:
    past=[N[e] for e in range(d-30,d) if e in N and not z0<=e<=z1]
    if len(past)<15: continue
    s=np.cumsum(np.sum(past,0)); s/=s[-1]; hi=np.argmax(s>.95); lo=np.argmax(s>.75); q=Q[d]; R[d]=[q[1,hi:].sum()-q[0,hi:].sum(),q[:,hi:].sum(),q[1,:lo].sum()-q[0,:lo].sum(),q[:,:lo].sum()]
def wk(d,i): v=[R[e] for e in range(d-6,d+1) if e in R]; return sum(x[i] for x in v)/sum(x[i+1] for x in v) if len(v)>=5 else None
dd=[d for d in range(min(R),max(R)+1) if wk(d,0) is not None]; C={}
W=np.array([[wk(d,0),wk(d,2)] for d in dd])
for i,d in enumerate(dd):
    h=W[max(0,i-364):i+1]
    if len(h)>=300: z=(W[i]-h.mean(0))/h.std(0,ddof=1); C[d]=np.clip(z[0]-z[1],-3,3)
p=pd.read_csv('/tmp/who2/cm_btc.csv',parse_dates=['time']); l=np.log(p.PriceUSD.values); t=(p.time.dt.tz_localize(None)-pd.Timestamp(0)).dt.days.values; l=dict(zip(t,l)); X=[];Y=[]
for d in C:
    D=d+1
    if D+5 not in l: continue
    L=np.array([l[D-k] for k in range(200)]); s=np.diff(L[:61]).std(ddof=1); Y.append((l[D+5]-l[D])/s); X.append([C[d]]+[l[D]-l[D-k] for k in(5,30,90)]+[l[D]-np.log(np.exp(L).mean()),s])
r=lambda v:(rankdata(v)-len(v)/2-.5)/(len(v)/12**.5); X=np.column_stack([np.ones(len(Y))]+[r(c) for c in np.array(X).T]); y=r(Y); G=np.linalg.lstsq(X[:,[0,2,3,4,5,6]],np.c_[X[:,1],y],rcond=None)[0]; e=np.c_[X[:,1],y]-X[:,[0,2,3,4,5,6]]@G; v=e[:,0]@e[:,1]/np.sqrt((e[:,0]@e[:,0])*(e[:,1]@e[:,1]))
w=e[:,0]*(e[:,1]-v*e[:,0]*e[:,1].std()/e[:,0].std()); K=60; S=w@w+2*sum((1-k/(K+1))*(w[k:]@w[:-k]) for k in range(1,K+1)); print('main number rebuilt %+.3f (%.3f) n %d'%(v,S**.5/np.sqrt((e[:,0]@e[:,0])*(e[:,1]@e[:,1])),len(y)))
