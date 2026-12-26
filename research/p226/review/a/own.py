"""Reviewer a: own arithmetic, independent of bench.py. Reads only saved raw files, all before 2025-07-01."""
import numpy as np, pandas as pd, json, glob, os
RAW="/tmp/e8/raw"; END=pd.Timestamp("2025-07-01"); D=pd.Timedelta(days=1); P226="/home/user/mint/research/p226"
def mint():
    x=pd.read_parquet(f"{RAW}/t3/best.parquet").fillna(0); e=pd.read_parquet(f"{RAW}/t3/exposure.parquet")
    x["hb"]=e.btc.reindex(x.index).fillna(0); x["hg"]=e.gold.shift(1).reindex(x.index).fillna(0); return x["2015-07-20":]
def px(): return pd.read_parquet(f"{RAW}/t3/px.parquet")
def eq(base,new):
    k=np.std(base)/np.std(new); return 36500*(np.mean(new)*k-np.mean(base))
def boot(base,new,L=91,B=2000,seed=11):
    """circular block bootstrap of the equal-risk gain"""
    x,y=np.asarray(base),np.asarray(new); n=len(x); g=np.random.default_rng(seed); o=[]
    for _ in range(B):
        s=g.integers(0,n,int(np.ceil(n/L))); i=((s[:,None]+np.arange(L))%n).ravel()[:n]; o.append(eq(x[i],y[i]))
    o=np.array(o); v=eq(x,y); return v,o.std(),v-np.quantile(o-o.mean(),.95),v-np.quantile(o-o.mean(),.05)
def tb():
    a=pd.read_csv(f"{RAW}/t3/dtb3.csv",index_col=0,parse_dates=True).iloc[:,0]; a=pd.to_numeric(a,errors="coerce").ffill()/36500
    return a.reindex(pd.date_range(a.index[0],END-D)).ffill()
def stream(s,share=.2,cap=2.,minp=60):
    """MINT + stream, 20% of MINT's risk, trailing 180 days, two days old"""
    M=mint().best; s=s.reindex(pd.date_range(s.index[0],END-D)).fillna(0); ix=M.index[M.index>=s.index[0]]; s=s.reindex(ix) if s.index[0]>M.index[0] else s.reindex(M.index)
    M=M[s.index]; v=s.rolling(180,min_periods=minp).std().shift(2); vb=M.rolling(365,min_periods=60).std().shift(2); w=(share*vb/v).replace([np.inf,-np.inf],np.nan).clip(upper=cap); k=w.notna(); return M[k],(M+w*s)[k],w[k]
def show(n,b,y): v=boot(b,y); print(f"{n:42s} {b.index[0].date()} n={len(b)} eq={v[0]:+.2f} se={v[1]:.2f} [{v[2]:+.2f},{v[3]:+.2f}] raw={36500*(y-b).mean():+.2f} addrisk={(y-b).std()/b.std():.2f}",flush=True); return v
def mult(mb=None,mg=None,cm=1.):
    M=mint(); o=M.best.copy()
    for h,r,m,c in (("hb","btc",mb,.001),("hg","gold",mg,.0005)):
        if m is None: continue
        m=m.reindex(M.index).ffill().fillna(1); new=np.minimum(M[h]*m,.85); q=(new/M[h]).where(M[h]>1e-9,1.); o=o+.5*M[r]*(q-1)-.5*c*cm*(new-M[h]).diff().abs().fillna(0)
    return o
