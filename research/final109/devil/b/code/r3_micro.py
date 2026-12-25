"""Rebuild BYAKUGAN (order book), CARRY-K5/K2 (Chicago futures against funding), GOLD-CALM, VV-FLOW (value of a better swing forecast), MAG-NEWS value."""
from common_b import *
print("BYAKUGAN: order book balance, 14 coins, daily mean, next day")
a=pd.read_parquet(f"{RAW}/f109_deriv/depth.parquet"); a["m"]=pd.to_datetime(a.m); a=a[a.m<END]; print(a.s.unique(),a.m.min(),a.m.max())
C=pd.read_parquet(f"{RAW}/income/coins.parquet"); C=C[C.date<END]; W=C.pivot(index="date",columns="s",values="c"); W.index=W.index.astype("datetime64[ns]")
for lo,hi in (("p-1","p1"),("p-5","p5")):
    a["z"]=np.log(a[lo]/a[hi]).replace([np.inf,-np.inf],np.nan); d=a.assign(d=a.m.dt.normalize()).groupby(["d","s"]).z.mean().unstack(); d.index=d.index.astype("datetime64[ns]"); nm=[c for c in d if c+"USDT" in W]; Z=d[nm].reindex(pd.date_range(d.index[0],d.index[-1])); r=W[[c+"USDT" for c in nm]].pct_change(fill_method=None).clip(-.5,.5); r.columns=nm; r=r.reindex(Z.index)
    zs=(Z-Z.rolling(60,min_periods=30).mean())/Z.rolling(60,min_periods=30).std(); v=r.ewm(halflife=20,min_periods=20).std()
    for h in (1,5):
        y=(r.rolling(h).sum().shift(-h)/(v*h**.5)).clip(-5,5); 
        def ln(M): 
            m=len(nm); x,q=M[:,:m],M[:,m:]; k=np.isfinite(x)&np.isfinite(q); return np.corrcoef(x[k],q[k])[0,1]
        M=np.c_[zs.clip(-3,3).values,y.values]; rep(f"{lo} raw horizon {h} pooled link",ln(M),boot(ln,M,28,500))
    b=(zs.clip(-2,2)*(.1/365**.5/v)).shift(1); g=(b*r).mean(axis=1).dropna(); t=b.diff().abs().mean(axis=1).reindex(g.index)
    for ct in (0,.0005): x=(g-ct*t); rep(f"  book cost {ct} SR",sr(x,365),boot(lambda q:sr(q[:,0],365),x.dropna().values[:,None],28,1000))
print("CARRY: Chicago front future yield less Binance funding")
import glob,os
f=pd.read_parquet("/tmp/work/f109_deriv/out/t1.parquet"); print(f.shape,f.columns.tolist()); print(f.groupby("c")[["prem","fund","net"]].mean())
dd=pd.read_parquet(f"{RAW}/r153_micro/um_dated.parquet"); print("binance dated",dd.head(2).to_string(),dd.s.unique()[:8])
