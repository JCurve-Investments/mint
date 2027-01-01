"""Devil's advocate: own loaders. Every series cut at 30 June 2025 at load."""
import numpy as np,pandas as pd,os
H=os.path.dirname(os.path.abspath(__file__)); R='/home/user/solve/raw/refine/'; CUT=pd.Timestamp('2025-06-30')
def cut(s): s=s[~s.index.duplicated()].sort_index(); return s[s.index.normalize()<=CUT]
def yf(n,c='adj'): return cut(pd.read_csv(R+f'e8/raw/b1/{n}.csv',index_col='date',parse_dates=True)[c].astype(float))
def fred(n):
    d=pd.read_csv(H+f'/fred/{n}.csv',na_values='.'); return cut(pd.Series(d.iloc[:,1].astype(float).values,index=pd.to_datetime(d.iloc[:,0]))).dropna()
def btc_hour():
    d=pd.read_csv(R+'ext/coinbase_btcusd_1h.csv'); s=pd.Series(d.close.values.astype(float),index=pd.to_datetime(d.open_time,utc=True)+pd.Timedelta(hours=1))
    s.index=s.index.tz_convert('America/New_York'); return s[s.index.tz_localize(None).normalize()<=CUT]
def btc16():
    s=btc_hour(); s=s[s.index.hour==16]; s.index=s.index.tz_localize(None).normalize(); return cut(s)
def r2(y,X):
    X=np.column_stack([np.ones(len(X)),X]); b=np.linalg.lstsq(X,y,rcond=None)[0]; e=y-X@b; return 1-(e@e)/((y-y.mean())@(y-y.mean()))
def adj(r,n,p): return 1-(1-r)*(n-1)/(n-p-1)
