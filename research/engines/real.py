"""real worlds in the same shape, cut at 30 June 2025"""
import sys; sys.path.insert(0,'/home/user/mint/research/institute')
import numpy as np,pandas as pd
END=pd.Timestamp('2025-07-01')
def btc(fund=.03):
    from rules5 import REAL,eng,RD
    P=REAL.p; p=P[::6]; lo=REAL.L.reshape(-1,6).min(1)/p[:-1]; n=len(p)-1; D=n//4
    f=np.full(D,fund) if not isinstance(fund,str) else eng.world('real').fund[:D]
    return dict(asset='btc',p=p.astype(float),lo=np.minimum(lo,1.),ir=REAL.ir[:D]*365,fund=f,hurt=np.ones(n),stop=np.zeros(n,bool),fail=None,S0=0,days=RD[:D])
def daily(c,l=None,ir=None,asset='gold'):
    n=len(c)-1; T=pd.read_csv('/tmp/ext/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0]; T=pd.to_numeric(T,errors='coerce')[:'2025-06-30']; r=np.maximum(T.reindex(c.index,method='ffill').fillna(2.)/100-.0025,0).values[:-1]
    return dict(asset=asset,p=c.values.astype(float),lo=np.ones(n) if l is None else l,ir=r,fund=np.zeros(n),hurt=np.ones(n),stop=np.zeros(n,bool),fail=None,S0=0,days=c.index[:-1])
def panel():
    y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','m','l','c']); y['date']=pd.to_datetime(y.date).values.astype('datetime64[ns]'); return y[y.date<END]
def gold():
    y=panel(); g=y[y.m=='GC=F'].set_index('date'); c=g.c.dropna(); l=(g.l.shift(-1)/g.c).reindex(c.index).values[:-1]; return daily(c,np.clip(np.nan_to_num(l,nan=1.),.85,1.))
def gld():
    g=pd.read_csv('/tmp/e8/raw/y_GLD.csv',index_col=0,parse_dates=True).close.dropna(); return daily(g[g.index<END])
