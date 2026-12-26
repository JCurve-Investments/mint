"""Own rebuild of Q2(b) on other markets and Q4 on day pairs; no engine code for the book."""
import numpy as np,pandas as pd,sys
from numba import njit
END=pd.Timestamp('2025-07-01')
@njit
def run(p,ppy,tgt,down,cost):
    n=len(p); L=.5**(1/20); v=np.nan; h=0.; e=k=1.; o=np.zeros(n)
    for i in range(1,n):
        r=p[i]/p[i-1]-1; rr=min(max(r,-.95),3.); o[i]=h*rr; e*=1+h*r; k=max(k,e); v=r*r if np.isnan(v) else L*v+(1-L)*r*r; s=v**.5
        w=0.
        if i>=30 and p[i]>p[i-30]: w=min(min(tgt/(s*ppy**.5),1.)*(.5 if e<.85*k else 1.),.85) if s>0 else min(1.,.85)
        if abs(w-h)>.2 or h-w>down or (w==0 and h>0): o[i]-=abs(w-h)*(cost+.02*s); h=w
    return o
Y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','adj','m']); Y['date']=pd.to_datetime(Y.date); Y=Y[(Y.date<END)&~Y.m.isin(['GC=F','GLD','IAU','BTC-USD','BTC=F','GBTC','IBIT','GLDM'])]
C=pd.read_parquet('/tmp/e8/raw/trend/coins_daily.parquet'); C=C[C.index<END]
def d(s,ppy,t): a=run(s.values.astype(float),ppy,t,9.,.0008); b=run(s.values.astype(float),ppy,t,.1,.0008); return None if a.std()==0 or b.std()==0 else pd.Series((b/b.std()-a/a.std()),s.index)
co={c:d(C[c].dropna(),365.,.4) for c in C}; ot={}
for m,g in Y.groupby('m'):
    s=g.set_index('date').adj; s=s[s>0].dropna(); s=s[~s.index.duplicated()]
    if len(s)>1500: ot[m]=d(s,252.,.12)
for n,D,ppy in(('coins',co,365.),('others',ot,252.)):
    D={k:v for k,v in D.items() if v is not None}; x=pd.DataFrame(D).mean(axis=1).dropna().sort_index().values; g=np.random.default_rng(1); nb=len(x)//91+1
    z=np.array([x[((g.integers(0,len(x),nb)[:,None]+np.arange(91))%len(x)).ravel()[:len(x)]].mean() for _ in range(3000)])*ppy**.5; print(n,len(D),'markets',round(x.mean()*ppy**.5,4),'(',round(z.std(),4),') p',round((z<=0).mean(),3))
