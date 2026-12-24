"""Devil B: own helpers, independent of the teams' code."""
import sys, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
RAW="/tmp/e8/raw"; END=pd.Timestamp("2025-07-01")
def cs(f,c=None):
    x=pd.read_csv(f,index_col=0,parse_dates=True); x=x[x.index<END]; x.index=x.index.astype("datetime64[ns]"); return x if c is None else x[c]
def btc():
    x=pd.read_csv(f"{RAW}/r153_info/cm_btc.csv",parse_dates=["time"]).set_index("time").PriceUSD.dropna(); x=x[x.index<END]; x.index=x.index.astype("datetime64[ns]"); return x.asfreq("D").ffill()
def sr(x,ppy): x=np.asarray(x,float); s=x.std(); return x.mean()/s*ppy**.5 if s>0 else np.nan
def boot(f,X,L,B=2000,seed=3):
    """moving-block bootstrap of f over rows of X (common dates across markets)"""
    X=np.asarray(X,float); n=len(X); g=np.random.default_rng(seed); k=int(np.ceil(n/L)); o=[]
    for _ in range(B):
        i=(g.integers(0,n-L+1,k)[:,None]+np.arange(L)).ravel()[:n]; o.append(f(X[i]))
    return np.array(o)
def dsr(ppy): return lambda Z: sr(Z[:,0],ppy)-sr(Z[:,1],ppy)
def rep(n,v,d): d=d[np.isfinite(d)]; print(f"  {n}: {v:+.3f} ({d.std():.3f}) boot 5/50/95 {np.quantile(d,.05):+.2f} {np.quantile(d,.5):+.2f} {np.quantile(d,.95):+.2f}",flush=True); return v,d.std()
