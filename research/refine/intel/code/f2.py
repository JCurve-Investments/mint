"""F cycle 2: the alarm of amendment 3 on March 2018 to December 2020; delays; money."""
from feat import *; import fetch as X
fn=D+"spot_old.parquet"
if not os.path.exists(fn):
    def g(a):
        s,m=a; b=X.get(f"https://data.binance.vision/data/spot/monthly/klines/{s}USDT/1h/{s}USDT-1h-{m}.zip")
        if b is None: return None
        q=X.csv(b,header=None).iloc[:,[0,1,2,3,4,7]].astype(float); q.columns=list("tohlcq"); q["s"]=s; return q
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(8) as p: r=[q for q in p.map(g,[(s,str(m)) for s in "BTC ETH BNB LTC NEO XRP ADA XLM EOS TRX ETC".split() for m in pd.period_range("2017-08","2020-12",freq="M")]) if q is not None]
    pd.concat(r).to_parquet(fn)
q=pd.read_parquet(fn); q["t"]=pd.to_datetime(q.t.astype("int64"),unit="ms"); q["p"]=np.log(q.h/q.l)**2/(4*np.log(2)); mk=q.groupby(["t"]).p.mean(); day=mk.groupby(mk.index.normalize()).mean(); old=pd.Series(day.values,day.index+pd.Timedelta("1D"))   # known at 00:00
G="/home/user/mint/research/grand3/crash/out/"; Z=pd.read_csv(G+"daily_bo.csv",index_col=0,parse_dates=True); Y=pd.read_csv(G+"daily_cd.csv",index_col=0,parse_dates=True); O={}
idx,S,A=panel_h(); T0=idx.hour==0; new=pd.Series(roll(np.nanmean(np.log(A["h"]/A["l"])**2/(4*np.log(2)),1)[:,None],24)[T0,0],idx[T0])
f=pd.read_parquet(D+"fund.parquet"); f["d"]=pd.to_datetime(f.t.astype("int64"),unit="ms").dt.ceil("D"); F=f.groupby(["d","s"]).f.sum().unstack().mean(1).rolling(3).mean()
rk=lambda s:s.rolling(365,min_periods=60).rank(pct=True)
def ev(y,on,seed=1):
    v=y.values; o=on.reindex(y.index).fillna(True).values.astype(float); k=v.sum(); a=(v*o).sum()/k; ix=bidx(len(v),91,1000); b=(v*o)[ix].sum(1)/v[ix].sum(1); r=np.random.default_rng(seed); pl=np.array([(v*np.roll(o,j)).sum()/k for j in r.integers(30,len(o)-30,2000)]); return dict(days=len(v),fill_days=int((v!=0).sum()),ready=o.mean(),kept=a,se=b.std(),gain_over_random=a-o.mean(),gain_se=(b-o[ix].mean(1)).std(),p=(pl>=a).mean(),income_per_ready_day=a/o.mean(),switches=np.abs(np.diff(o)).sum()/len(o)*365)
y=Z.b_C["2018-03-01":"2020-12-31"]
for lag in (0,1,2):
    on=(rk(old)>.5).shift(lag); O[f"old days lag{lag}"]=ev(y,on); print("OLD lag",lag,clean(O[f"old days lag{lag}"]))
    z=y.copy(); z["2020-03-08":"2020-03-20"]=0; O[f"old days no March 2020 lag{lag}"]=ev(z,on); print("  no March",clean(O[f"old days no March 2020 lag{lag}"]))
for y_ in (2018,2019,2020): v=y[str(y_)]; O[f"old {y_}"]=ev(v,(rk(old)>.5)); print(y_,clean(O[f"old {y_}"]))
for nm,v in (("fresh pairs",Y.c_C["2021":"2025-06-30"]),("coin contracts",Y.d_C["2021":"2025-06-30"]),("pairs 1-100",Z.b_C["2021":"2025-06-30"])):
    for an,s in (("coins' range",rk(new)>.5),("funding",rk(F)>.5),("range or funding",(rk(new)>.5)|(rk(F)>.5)),("range above .67",rk(new)>.67)):
        for lag in (0,1,2): O[f"{nm}|{an}|lag{lag}"]=ev(v,s.shift(lag)); print(nm,an,lag,clean({k:O[f"{nm}|{an}|lag{lag}"][k] for k in ("ready","kept","se","p","income_per_ready_day","switches")}))
save("f2",O)
