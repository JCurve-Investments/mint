"""CARRY-K5 dated part rebuilt from Binance dated futures and spot; settle and best-size table; GBTC-MOOD and FG-DISP errors."""
from common_b import *
import glob
u=pd.read_parquet(f"{RAW}/r153_micro/um_dated.parquet"); u["d"]=pd.to_datetime(u.t*60,unit="s"); print(u.s.nunique(),"contracts",u.groupby("s").d.agg(["min","max"]).head(3).to_string())
C=pd.read_parquet(f"{RAW}/income/coins.parquet"); C=C[C.date<END]; F=pd.read_parquet(f"{RAW}/income/funding.parquet"); F["d"]=pd.to_datetime(F.t,unit="s"); R=[]
P=btc(); SH=int(sys.argv[1])
for s,g in u.groupby("s"):
    b_,e=s.split("_"); ex=pd.Timestamp("20"+e)+pd.Timedelta(hours=8); 
    if ex>=END: continue
    g=g.set_index("d").c.sort_index(); sp=P if b_=="BTCUSDT" else C[C.s==b_].set_index("date").c; sp.index=pd.DatetimeIndex(sp.index)
    t0=ex.normalize()-pd.Timedelta(days=84); q=g[(g.index>=t0)&(g.index<t0+pd.Timedelta(days=5))]
    if not len(q): continue
    off=(q.index[0]-q.index[0].normalize()); day=q.index.normalize(); k=(q.values/sp.reindex(day-pd.Timedelta(days=SH)).values-1); prem=np.nanmedian(k); f=F[(F.s==b_)&(F.d>q.index[0])&(F.d<=ex)].f; 
    if len(f)<200: continue
    R.append((b_,ex,100*prem,100*f.sum()))
T=pd.DataFrame(R,columns=["s","ex","prem","fund"]); T["g"]=T.prem-T.fund; print(T.groupby("s")[["prem","fund","g"]].mean().round(2),len(T)); q=T.groupby("ex").g.mean(); print("dated less funding, % a quarter:",round(q.mean(),2),"error",round(q.std()/len(q)**.5,2),"quarters",len(q),"; from 2022:",round(q["2022":].mean(),2),round(q["2022":].std()/len(q["2022":])**.5,2))
