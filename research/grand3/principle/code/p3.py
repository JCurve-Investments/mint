import pandas as pd,numpy as np,zipfile,io,sys,json,os
from functools import lru_cache
D="/home/user/w/data/r3/principle/"; part=sys.argv[1]
a,b=dict(design=("2020","2022-12-31 23:59"),confirm=("2023","2025-06-30 17:00"))[part]
@lru_cache(400)
def day(s,x):
    f=f"{D}f1m/{s}-1m-{x}.zip"
    if not os.path.exists(f): return None
    z=zipfile.ZipFile(f); t=z.read(z.namelist()[0]).decode().splitlines()
    if t[0].startswith("open"): t=t[1:]
    v=np.array([[float(y) for y in l.split(",")[:8]] for l in t]); return v
def win(s,T,lo,hi):
    p=[day(s,x) for x in sorted({(T+pd.Timedelta(minutes=lo)).strftime("%Y-%m-%d"),(T+pd.Timedelta(minutes=hi)).strftime("%Y-%m-%d")})]
    if any(q is None for q in p): return None
    v=np.concatenate(p); m=((v[:,0]-T.value/1e6)/60000).round().astype(int); g=np.full((hi-lo+1,8),np.nan); k=(m>=lo)&(m<=hi); g[m[k]-lo]=v[k]
    return g
E=pd.read_csv(D+"p3_events.csv",parse_dates=["T"]); E=E[(E['T']>=a)&(E['T']<=b)]; R=[]
for s,T,f in zip(E.s,E['T'],E.f):
    g=win(s,T,-60,302)
    if g is None or np.isnan(g[[59,60,61,62,121],1]).any(): continue
    sg=-np.sign(f); O=g[:,1]; z=60
    main=sg*(O[z+61]/O[z+1]-1); first=sg*(O[z+1]/g[z-1,4]-1); pre=sg*(g[z-1,4]/O[z-60]-1) if O[z-60]==O[z-60] else np.nan
    pl=sg*(O[z+301]/O[z+241]-1) if not np.isnan(O[[z+301,z+241]]).any() else np.nan
    h={f"h{k}":sg*(O[z+1+k]/O[z+1]-1) for k in (5,15,120,230)}
    ref=g[z-1,4]; bid=ref*(1-sg*.01); lohi=g[z:z+5,3] if sg>0 else -g[z:z+5,2]; hit=np.nanmin(lohi)<(bid*(1-.0002) if sg>0 else -bid*(1+.0002)); wk=sg*(O[z+61]/bid-1)-.0007 if hit else np.nan
    R.append(dict(s=s,T=T,f=f,main=main,first=first,pre=pre,placebo=pl,wick=wk,vol=np.nansum(g[z:z+5,7])/5,**h))
R=pd.DataFrame(R); R["day"]=R['T'].dt.date; R.to_parquet(f"{D}p3_{part}.parquet")
def cl(x,c=0):
    x=x.dropna(); d=(x-c).groupby(R.day.reindex(x.index)); n,sm=d.count(),d.sum(); m=sm.sum()/n.sum(); se=np.sqrt(((sm-m*n)**2).sum())/n.sum(); return dict(n=int(n.sum()),days=len(n),pct=round(100*m,3),se=round(100*se,3),t=round(m/se,2))
O=dict(main_net=cl(R.main,.002),main_gross=cl(R.main),neg=cl(R.main[R.f<0],.002),pos=cl(R.main[R.f>0],.002),first_minute=cl(R["first"]),hour_before=cl(R.pre),placebo_gross=cl(R.placebo),planted=cl(R.main+.003,.002),wick_net=cl(R.wick))
for k in (5,15,120,230): O[f"hold{k}_gross"]=cl(R[f"h{k}"])
for lo,hi in ((.005,.01),(.01,.02),(.02,1)): k=(R.f.abs()>=lo)&(R.f.abs()<hi); O[f"rate {lo}-{hi} gross"]=cl(R.main[k]); O[f"rate {lo}-{hi} first minute"]=cl(R["first"][k])
O["years"]={int(y):cl(R.main[R['T'].dt.year==y],.002) for y in R['T'].dt.year.unique()}
O["median 1-min turnover"]=float(R.vol.median()); json.dump(O,open(f"../out/p3_{part}.json","w"),indent=1)
for k,v in O.items(): print(k,v)
