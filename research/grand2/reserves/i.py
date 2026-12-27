"""Where the fund-only reserve's gain comes from: carry, imbalance between resets, costs. Also what size of a night move does."""
import sys; sys.path.insert(0,"/home/user/w/r/research/grand2/reserves"); import real as A, g as GG, numpy as np, pandas as pd, json; from d_util import get,bill
p=A.panel("BTC"); bt=get("BITI").r.reindex(p.index); j0=bt.dropna().index[1]; ds=np.r_[0,np.diff(p.index.values).astype("timedelta64[D]").astype(int)]; mod=-GG.futret(p)+bill(p.index)-.0095*ds/365; ok=(p.index<j0)|bt.notna().values; mix=mod.where(p.index<j0,bt)[ok]; q=p[ok]; h=A.lag(A.signal(p))[ok]; O={}
s=lambda r:{a:[A.stat(r,b)["extra"],A.stat(r,b)["se"],A.stat(r,b)["fall"]] for a,b in (("all",None),("2022","2022"),("2023","2023"))}
pure=GG.go(q,h,20000,mix,now=True,k=0.,band=0.); O["pure carry: put back daily, no trading cost"]=s(pure)
for b in (.01,.02,.03,.04,.05,.06,.07,.08,.1): r0=GG.go(q,h,20000,mix,now=True,k=0.,band=b); r=GG.go(q,h,20000,mix,now=True,band=b); O[f"band {b}"]=dict(net=s(r),imbalance=s(r0-pure),cost=r.attrs["cost_points_a_year"],resets=r.attrs["resets"]); print(b,O[f"band {b}"])
print("pure",O["pure carry: put back daily, no trading cost"])
c=np.array([O[f"band {b}"]["cost"] for b in (.02,.03,.05)]); O["honest estimate = pure carry less the cost of the 5% band"]={a:round(O["pure carry: put back daily, no trading cost"][a][0]-GG.go(q,h,20000,mix,now=True).attrs["cost_points_a_year"]*(1 if a=="all" else 1.),2) for a in ("all","2022","2023")}; print(O["honest estimate = pure carry less the cost of the 5% band"])
E=GG.go(q,h,20000,mix,now=True); Z={}
for a in ("2017","2022","2023"):                                       # cost in each window
    n=GG.go(q,h,20000,mix,now=True,k=0.)[a:]; d=(n-E[a:]); y=((n.index[-1]-n.index[0]).days+1)/365.25; Z[a]=round(100*float(d.sum())/y,2)
O["cost of the 5% band by window"]=Z; print("cost",Z)
for M in (4000,8000,100000):
    n0=GG.go(q,h,M,mix,now=True,k=0.); n1=GG.go(q,h,M,mix,now=True); O[f"carry less cost, sleeve ${M}"]={a:[round(A.stat(pure-(n0-n1),b)["extra"],2),A.stat(pure-(n0-n1),b)["se"]] for a,b in (("all",None),("2022","2022"),("2023","2023"))}; print(M,O[f"carry less cost, sleeve ${M}"])
n0=GG.go(q,h,20000,mix,now=True,k=0.); adj=pure-(n0-E); O["carry less cost, sleeve $20000"]=s(adj); print(20000,O["carry less cost, sleeve $20000"]); adj2=pure-2*(n0-E); O["same, cost x2"]=s(adj2); print("x2",O["same, cost x2"]); adj.to_csv(A.RUN+"adj.csv")
json.dump(O,open(A.OUT+"g_source.json","w"),indent=1,default=float)
