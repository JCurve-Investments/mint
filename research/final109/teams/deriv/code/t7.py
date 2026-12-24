"""Order book depth: balance of waiting money and the next day; depth after sharp falls."""
from cm import *
d=pd.read_parquet(f"{NEW}/depth.parquet");d["h"]=pd.to_datetime(d.m.str[:13],format="%Y-%m-%d %H");P_=pd.read_parquet(f"{RAW}/income/perp.parquet").drop_duplicates(["s","date"]).pivot(index="date",columns="s",values="c")
d["im1"]=(d["p-1"]-d.p1)/(d["p-1"]+d.p1);d["im5"]=(d["p-5"]-d.p5)/(d["p-5"]+d.p5);d["day"]=d.h.dt.normalize();G=d.groupby(["day","s"])[["im1","im5","p-1","p1"]].mean();z90=lambda q:b.standard(q,90,45);R={}
print("days per coin",d.groupby("s").day.nunique().to_dict())
for nm in("im1","im5"):
    I=G[nm].unstack().asfreq("D");P={}
    for s in I:y=np.log(P_[s+"USDT"]).diff().shift(-1).reindex(I.index).clip(-.5,.5);P[s]=(z90(I[s]),y)
    import slow
    o=slow.verdict(P,1,1,cost=.001,code="x_depth_"+nm);print("PRIMARY" if nm=="im1" else "second",nm,"honest",{k:r4(v) for k,v in o["honest_link"].items()},"link",r4({k:o["link"][k] for k in("link","se","right_sign","markets")}),"need",o["needed"],"BTC need",o["needed_bitcoin"]);print("  book",r4(o["book_net"]),"gross",r4(o["book_gross"]),"MINT",o["book"]["eq_pp"],o["book"]["se"],"rho",o["rho"]);print("  BTC alone",r4(honest({"BTC":P["BTC"]})["plain"]))
    j=o["book"]
# five days
P5={};I=G.im1.unstack().asfreq("D")
for s in I:P5[s]=(z90(I[s]),np.log(P_[s+"USDT"]).diff().shift(-1).reindex(I.index).clip(-.5,.5))
print("next 5 days",{k:r4(v) for k,v in honest(P5,h=5).items()})
# Bitcoin's own book beside MINT
z,y=P5["BTC"];g,n,n2=res.book(z.dropna(),(np.exp(y.shift(1))-1)[z.first_valid_index():],.001,1);o=J(g,n,n2,"BYAKUGAN");print("Bitcoin book in MINT",{k:o[k] for k in("eq_pp","se","hi","x2cost_pp","window")})
# depth after falls
f=pd.read_parquet("/tmp/work/micro/out/fall15_trades.parquet");print(f.columns.tolist(),len(f));d["t10"]=pd.to_datetime(d.m+"0");K=[]
for s in ["SOL","XRP","DOGE","ADA","LINK","AVAX","LTC","DOT","BNB","BCH","ETC","FIL","BTC","ETH"]:
    q=pd.read_parquet(f"{N_}/k15.parquet",filters=[("s","==",s+"USDT")])
    if not len(q):q=pd.read_parquet(f"{N_}/f15_perp.parquet",filters=[("s","==",s+"USDT")])
    if not len(q):continue
    q=q.sort_values("t");c=pd.Series(q.c.values,pd.to_datetime(q.t.astype("int64")*60,unit="s")).asfreq("15min");r=np.log(c).diff();sd=(r*r).rolling(672,min_periods=500).mean().shift(1)**.5;ev=c.index[(r/sd<-5).fillna(False)];x=d[d.s==s].set_index("t10");dep=x.p1;base=dep.rolling(1008,min_periods=300).median();t=ev+pd.Timedelta(minutes=30);v=dep.reindex(t.floor("10min"));w=base.reindex(t.floor("10min"));K.append(pd.DataFrame(dict(s=s,ask=v.values,usual=w.values)).dropna())
if K:K=pd.concat(K);K["r"]=K["ask"]/K.usual;print("cases",len(K),"money offered within 1% right after falls, share of usual: median",K.r.median(),"tenth",K.r.quantile(.1),"ask depth usd median",K.groupby("s")["ask"].median().round(0).to_dict())
