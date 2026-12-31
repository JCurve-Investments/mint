import numpy as np,pandas as pd
def fr(s): d=pd.read_csv(f'/tmp/opt6/{s}.csv'); return pd.Series(pd.to_numeric(d.iloc[:,1],errors='coerce').values,pd.to_datetime(d.iloc[:,0])).dropna()
G=pd.read_csv('/tmp/opt6/y_GLD.csv',index_col=0,parse_dates=True).adj[:'2025-06-30']; iv=fr('GVZCLS'); c=np.log(G); r=c.diff(); B=pd.read_csv('/home/user/mint/research/bottle2/base_gold.csv',index_col=0,parse_dates=True)
off=B.held.reindex(G.index).ffill()<.05; side=(c-c.shift(60)).abs()<.5*r.rolling(60).std()*60**.5; gate=(off|side).shift(1)==True
ix=G.index[(G.index>=iv.index[0])&(G.index<=iv.index[-1])]; V=(iv.reindex(ix).ffill()/100).values; R=r.reindex(ix).fillna(0).values; g=gate.reindex(ix).values; lab=B.sideways.reindex(ix).fillna(False).astype(bool).values
def book(cost,on):
    n=len(V); P=np.zeros(n)
    for i in range(n-1):
        if not on[i]: continue
        K=V[i]-cost; mx=1.5*K; prev=0; acc=0
        for j in range(1,22):
            if i+j>=n: break
            acc+=R[i+j]**2*252/21; m=acc+(21-j)/21*V[i+j]**2; pl=max((K*K-m)/(2*K),-mx)/mx; P[i+j]+=pl-prev; prev=pl
    return pd.Series(P*.02/21*100,ix)
def est(s): 
    m=len(s)//63; b=s.values[-m*63:].reshape(m,63).mean(1); return f'{252*s.mean():+.2f} ({252*b.std(ddof=1)/m**.5:.2f})'
for co in(0,.005,.01,.015,.02,.022,.03): s=book(co,g); print(co,'gate',est(s),'other',est(book(co,~g)),'truly sideways',est(s.where(lab,0)),'else',est(s.where(~lab,0)),'since 2013',est(s['2013':]),'2016 on',est(s['2016':]))
a=book(.01,np.ones(len(V),bool)); print('always 1pt sideways',est(a.where(lab,0)),'else',est(a.where(~lab,0)))
