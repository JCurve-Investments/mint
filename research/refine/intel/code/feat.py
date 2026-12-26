"""Hourly panel -> range forecast scores at 00:00 UTC each day. All inputs known at the decision."""
from lib import *
def build(alter=None):
    idx,S,A=panel_h(); 
    if alter: A=alter(idx,A)
    h,l,c=A["h"],A["l"],A["c"]; bad=(h<l)|(l<=0); pk=np.where(bad,np.nan,np.log(h/l)**2/(4*np.log(2))); T0=idx.hour==0; F={}
    lg=lambda x:np.log(x+1e-9)
    for n in (4,24,168,720): F[f"r{n}"]=lg(roll(pk,n))[T0]
    d=idx[T0]; cd=pd.DataFrame(c[T0],d,S); F["ew"]=np.log(np.column_stack([ewsd(cd[s].pct_change(fill_method=None).values) for s in S])+1e-9)
    dv=pd.read_parquet(D+"dvol_BTC.parquet"); dv=pd.Series(dv.c.values,pd.to_datetime(dv.t,unit="ms")+pd.Timedelta("1h")); dv=dv.reindex(d,method="ffill",limit=3); F["dvol"]=np.repeat(np.log(dv.values/100/365**.5)[:,None],len(S),1)
    f=pd.read_parquet(D+"fund.parquet"); f["t"]=pd.to_datetime(f.t.astype("int64")//60000*60000,unit="ms"); f=f[f.t<END]; f["d"]=(f.t).dt.ceil("D"); f=f.groupby(["d","s"]).f.sum().unstack().reindex(d)[S]; F["fund"]=f.rolling(3,min_periods=1).mean().values*365; F["afund"]=np.abs(F["fund"])
    o=pd.read_csv("/tmp/e8/raw/um_metrics.csv",parse_dates=["t"]).set_index("t").oi; o=o[o.index<END].sort_index().resample("6h").last().reindex(d,method="ffill",limit=2); F["oi"]=np.repeat(np.log(o/o.shift(7)).clip(-1,1).values[:,None],len(S),1)
    rm=np.concatenate(list(relmin().values())); rd=pd.DatetimeIndex(pd.to_datetime(rm,unit="m")).normalize(); F["rel"]=np.repeat(d.isin(rd).astype(float)[:,None],len(S),1)
    N=heads(); day=N.t.dt.ceil("D"); n=N.groupby(day).size().reindex(d).astype(float); n[d>pd.Timestamp("2025-01-26")]=np.nan; F["news"]=np.repeat(np.log(n/n.rolling(30,min_periods=15).mean().shift()).values[:,None],len(S),1)
    al=N.title.str.contains(ALARM).groupby(day).mean().reindex(d); al[n.isna()]=np.nan; F["alarm"]=np.repeat((al-al.rolling(30,min_periods=15).mean().shift()).values[:,None],len(S),1)
    Y={k:fwd_max(A["mh"],c,k)[T0] for k in (1,4,24,48)}; g=pd.DataFrame(pk[::-1]).rolling(24,min_periods=22).mean().values[::-1]; y=np.full_like(c,np.nan); y[:-1]=g[1:]; Y["pk"]=lg(y)[T0]
    return d,S,F,Y,cd
BASE=["r4","r24","r168","r720","ew"]
SETS=dict(S2=BASE,S3=BASE+["dvol"],S4=BASE+["afund","oi"],S5=BASE+["rel","news","alarm"])
def forecast(F,Y,d,names,first=2021,train=slice(None),need=None):
    """log range variance of the next 24 h; coefficients from earlier years only, pooled over coins"""
    X=np.stack([F[k] for k in names],-1); y=Y["pk"]; ok=np.isfinite(X).all(-1)&np.isfinite(y); P=np.full(y.shape,np.nan); yr=d.year.values
    for Q in range(first,2026):
        # quarterly refit
        for q in range(1,5):
            t0=pd.Timestamp(Q,3*q-2,1); te=(d>=t0)&(d<t0+pd.DateOffset(months=3)); tr=(d<t0-pd.Timedelta("1D"))[:,None]&ok; tm=np.zeros(y.shape,bool); tm[:,train]=True; tr&=tm
            if tr.sum()<300 or not te.any(): continue
            f=ols(X[tr],y[tr]); Z=X[te]; o=np.isfinite(Z).all(-1); p=np.full(o.shape,np.nan); p[o]=f(Z[o]); P[te]=p
    return P
