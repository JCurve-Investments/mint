"""Remedy c: quarter contract. Binance coin-margined quarters stand in for the CME quarter."""
from real import *; import glob, json, sys; sys.path.insert(0,".")
p=panel("BTC"); p=p[p.index>="2020-07-01"]; ts=(p.index+pd.Timedelta(hours=16)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None); Q={}
for f in sorted(glob.glob(DD+"cm/*.csv")):
    d=pd.read_csv(f); s=pd.Series(d.c.values,pd.to_datetime(d.t+3600,unit="s")); Q[T("20"+f[-10:-4])]=pd.Series(s.reindex(ts,method="ffill",tolerance=pd.Timedelta("3h")).values,p.index)
E=sorted(Q); q=p.copy(); q["exp"]=[next(e for e in E if e>=x) for x in p.index]; q["dte"]=[(e-x).days for e,x in zip(q.exp,q.index)]
q["F"]=[Q[e][x] if e>x else p.S[x] for e,x in zip(q.exp,q.index)]; print("missing",int(q.F.isna().sum())); q["F"]=(q.F/q.S).ffill()*q.S; q["b"]=q.F/q.S-1
am=(p.b*365/p.dte.where(p.dte>=5)); aq=(q.b*365/q.dte.where(q.dte>=5)); O={"yearly basis, CME month":am.groupby(am.index.year).mean().round(4).to_dict(),"yearly basis, Binance quarter":aq.groupby(aq.index.year).mean().round(4).to_dict(),"link":float(am.corr(aq))}
m=q.copy(); gap=(am-aq).rolling(60,min_periods=5).mean().shift(1).fillna(0); m["b"]=q.b+np.where(q.dte>0,gap*q.dte/365,0); m["F"]=q.S*(1+m.b)
O["level matched"]=(m.b*365/m.dte.where(m.dte>=5)).groupby(m.index.year).mean().round(4).to_dict(); X={}
for A in (10000,50000,250000):
    for menu,w in ((("std","mic"),.5),(("std","mic","nano"),.5),(("std","mic","nano"),.6)):
        for n,z in (("month",p),("quarter as quoted",q),("quarter, level matched",m)):
            for st in (False,True):
              for k in (1.,2.):
                r=sim(z,lag(signal(z)),.4*A,"BTC",menu,scale=True,settle=st,w=w,k=k); key=f"{A} {'nano' if len(menu)>2 else 'micro'} {int(w*100)}/{int(100-w*100)} {n}{' settle' if st else ''}{' cost x2' if k>1 else ''}"; O[key]={a:stat(r,y) for a,y in (("all",None),("2022","2022"),("2023","2023"))}|{"log":{i:round(float(j),2) for i,j in r.attrs.items()}}; X[key]=r
for k,v in O.items():
    if isinstance(v,dict) and "all" in v: print(f"{k:60s}",*(f"{v[a]['extra']:6.2f} ({v[a]['se']:.2f})" for a in ("all","2022","2023")),v["all"]["fall"],v["log"]["cost_points_a_year"],v["log"]["rolls"],v["log"]["cuts"])
    else: print(k,v)
json.dump(O,open(OUT+"a_quarter.json","w"),indent=1); pd.to_pickle(X,RUN+"aq.pkl")
