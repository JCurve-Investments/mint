import numpy as np, pandas as pd, json, os, glob
R='/tmp/e8/raw/'; D=R+'r4_income_trad/'; OUT='/home/user/mint/research/round4/income_trad/out/'
END=pd.Timestamp('2025-06-30')
def cut(x):
    x=x[x.index<=END]; assert x.index.max()<=END; return x
def fred(s):
    d=pd.read_csv(D+f'fred/{s}.csv',na_values='.'); return cut(pd.Series(d.iloc[:,1].values.astype(float),pd.to_datetime(d.iloc[:,0])).dropna())
_y=None
def px(m):
    "close (split adjusted) and dividend adjusted close"
    global _y
    if _y is None: _y=pd.read_parquet(R+'tech1/yahoo.parquet',columns=['date','c','adj','m'])
    d=_y[_y.m==m]
    if len(d): return cut(d.set_index('date')[['c','adj']].astype(float).dropna().sort_index())
    for f in (R+f'k5/y_{m}.json',R+f'v2/y_{m}.json'):
        if os.path.exists(f):
            j=json.load(open(f))['chart']['result'][0]; q=j['indicators']
            i=pd.to_datetime(j['timestamp'],unit='s',utc=True).tz_convert('America/New_York').tz_localize(None).normalize()
            c=np.array(q['quote'][0]['close'],float); a=np.array(q.get('adjclose',[{'adjclose':c}])[0]['adjclose'],float)
            x=pd.DataFrame({'c':c,'adj':a},i).dropna(); return cut(x[~x.index.duplicated()])
    if os.path.exists(R+f"y_{m}.csv"):
        d=pd.read_csv(R+f"y_{m}.csv",index_col=0,parse_dates=True); d.columns=[str(k).lower() for k in d.columns]; return cut(pd.DataFrame({"c":d["close"].astype(float),"adj":d.get("adj close",d.get("adj",d["close"])).astype(float)}).dropna())
    raise KeyError(m)
def blockse(f,x,block,n=2000,seed=1):
    "se of statistic f by moving blocks; x array (T,k)"
    x=np.asarray(x); T=len(x); rg=np.random.default_rng(seed); k=int(np.ceil(T/block)); o=[]
    for _ in range(n):
        s=rg.integers(0,T-block+1,k); i=(s[:,None]+np.arange(block)).ravel()[:T]; o.append(f(x[i]))
    return float(np.std(o))
def sr(x,py): return float(np.mean(x)/np.std(x)*np.sqrt(py))
def resid_sr(z,py):
    "z: income, factors..; Sharpe of intercept+residual"
    y=z[:,0]; X=np.c_[np.ones(len(y)),z[:,1:]]; b=np.linalg.lstsq(X,y,rcond=None)[0]; e=y-z[:,1:]@b[1:]
    return sr(e,py)
def betas(z):
    y=z[:,0]; X=np.c_[np.ones(len(y)),z[:,1:]]; return np.linalg.lstsq(X,y,rcond=None)[0]
def dd(x):
    e=np.r_[1,np.cumprod(1+np.asarray(x))]; return float((e/np.maximum.accumulate(e)-1).min())
