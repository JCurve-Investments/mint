"""Five lengths against one on markets not used: own code. Daily closes to June 2025; points a year at a 10% swing"""
import numpy as np,pandas as pd
from d_past import book,blocks
def vol(p): r=np.clip(p[1:]/p[:-1]-1,-.95,3); return np.r_[np.nan,np.sqrt(pd.Series(r**2).ewm(alpha=1-.5**(1/20),adjust=False).mean().values)]
C=pd.read_parquet('/tmp/e8/raw/trend/coins_daily.parquet'); C.index=pd.to_datetime(C.index); C=C[C.index<'2025-07-01']; print(list(C),C.index[0],C.index[-1])
Y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','adj','m','kind']); Y['date']=pd.to_datetime(Y.date); Y=Y[(Y.date<'2025-07-01')&~Y.m.isin(['GC=F','GLD','IAU','BTC-USD','BTC=F','GBTC','IBIT','GLDM'])]; fam=Y.drop_duplicates('m').set_index('m').kind
mk={c:(C[c].dropna(),365.,.40,'coins') for c in C if c not in('BTC','BTCUSDT') and C[c].notna().sum()>400}
for m,g in Y.groupby('m'):
    s=g.set_index('date').adj; s=s[s>0].sort_index(); s=s[~s.index.duplicated()]
    if len(s)>1500: mk[m]=(s,252.,.12,'other')
S={'X1':(30,),'E1':(20,25,30,35,40),'20':(20,),'25':(25,),'35':(35,),'40':(40,),'10-30':(10,15,20,25,30),'30-50':(30,35,40,45,50),'15-60':(15,20,30,45,60)}; T={}; sc={}
for m,(s,py,tg,kd) in mk.items():
    p=s.values.astype(float); v=vol(p); a=pd.Series(p).rolling(200).mean().values; b=np.r_[0,np.clip(p[1:]/p[:-1]-1,-.95,3)]; R={}
    for k,L in S.items(): w=np.mean([book(p,v,a,l,tg,py,True) for l in L],0); R[k]=np.r_[0,w[:-1]]*b-np.r_[0,np.abs(np.diff(w))]*(.0008+.02*np.nan_to_num(v,nan=.04))
    if min(r.std() for r in R.values())>1e-9: T[m]={k:pd.Series(r/r.std()*10*py**.5,s.index) for k,r in R.items()}
for kd in('coins','other'):
    ms=[m for m in T if mk[m][3]==kd]; F={k:pd.DataFrame({m:T[m][k] for m in ms}) for k in S}; print(kd,len(ms))
    for k in S:
        if k=='X1': continue
        d=(F[k]-F['X1']); x=d.mean(axis=1).dropna(); z=x.values[blocks(len(x),1000,91,4)].mean(1); q=d.mean(); print(f'  {k:6s} less one length of 30: {x.mean():+.2f} ({z.std():.2f}) markets up {np.mean(q>0):.2f}')
    one=sum(F[k] for k in('20','25','X1','35','40'))/5; d=F['E1']-one; x=d.mean(axis=1).dropna(); z=x.values[blocks(len(x),1000,91,4)].mean(1); print(f'  E1 less mean of its five single lengths {x.mean():+.2f} ({z.std():.2f}) markets up {np.mean(d.mean()>0):.2f}')
    if kd=='other': print((F['E1']-F['X1']).mean().groupby(fam.reindex(ms)).agg(['size','mean']).round(2).to_string())
    else: print((F['E1']-F['X1']).mean().round(2).to_dict())
