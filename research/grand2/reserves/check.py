"""Engine check on made-up prices."""
from real import *; import json
rng=np.random.default_rng(1); p=panel("BTC"); O={}
for nm,b0,rate in (("basis worth 10% a year above T-bills",None,.10),("basis equals T-bills",None,0.),("no basis, entry rule",0.,None)):
    v=[];
    for s in range(20):
        q=p.copy(); d=np.r_[0,np.diff(p.index.values).astype("timedelta64[D]").astype(int)]; q["S"]=20000*np.exp(np.cumsum(rng.normal(0,.035,len(p))*np.sqrt(np.maximum(d,1))-.0007*d)); q["rf"]=.03; y=(.03+rate) if rate is not None else 0.
        q["F"]=q.S*(1+y*q.dte/365+(rng.normal(0,.001,len(p)) if rate is None else 0)); q["b"]=q.F/q.S-1; w=np.ones(len(p),int) if rate is not None else lag(signal(q))
        r=sim(q,w,20000,ideal=True,k=0.,etf=False,interest=False,broker=0.,cushion=0.); r2=sim(q,w,1e7,etf=False); r3=sim(q,w,20000,ideal=True,k=0.,etf=False,interest=False,broker=0.,cushion=0.,fill=True); v.append((stat(r)["extra"],stat(r2)["extra"],r.attrs["avg_used"],stat(r3)["extra"]))
    v=np.array(v); O[nm]=dict(frictionless=v[:,0].mean().round(3),frictionless_gap_filled=v[:,3].mean().round(3),with_costs_10m=v[:,1].mean().round(3),share_in_coin=v[:,2].mean().round(3),expected=None if rate is None else round(100*v[:,2].mean()*(rate),2)); print(nm,O[nm])
json.dump(O,open(OUT+"check.json","w"),indent=1,default=float)
