"""Attacks on their own list of 926 confirm fills"""
import pandas as pd,numpy as np,json
z=pd.read_parquet("/home/user/w/data/r3/thinpairs/fills_confirm.parquet");I=pd.read_csv("/home/user/w/r/research/grand3/thinpairs/out/months_confirm.csv",index_col=0)
z["day"]=z.t//86400;z["h"]=z.m.str[:4]+np.where(z.m.str[5:].astype(int)<=6,"a","b")
def cl(z,by="day"):
    g=z.groupby(by).net.agg(["sum","count"]);m=g["sum"].sum()/g["count"].sum();k=len(g);se=(((g["sum"]-m*g["count"])**2).sum()*k/(k-1))**.5/g["count"].sum();return round(m,2),round(se,2),int(g["count"].sum()),k
O={}
O["all, by day / by month / by coin"]=[cl(z),cl(z,"m"),cl(z,"b")]
O["by half"]={h:cl(g) for h,g in z.groupby("h")};O["half x quote"]={f"{h} {q}":cl(g) for (h,q),g in z.groupby(["h","q"]) if g.day.nunique()>4}
print(json.dumps(O,indent=0))
s=z.groupby("day").net.sum();print("without best 1,3,5,10 days by sum",[round(z[~z.day.isin(s.nlargest(k).index)].net.mean(),2) for k in(1,3,5,10)],"months equal weight",z.groupby("m").net.mean().mean().round(2),"without 2 April 2025",cl(z[z.day!=pd.Timestamp("2025-04-02").timestamp()//86400]))
c=z.b.value_counts();print("coins",len(c),c.head(8).to_dict(),"days with most",z.day.value_counts().head(5).to_dict())
# several quotes of one coin in the same 10 s = one event
z=z.sort_values("t");e=z.groupby("b").t.diff().gt(60)|(~z.duplicated("b"));z["ev"]=e.groupby(z.b).cumsum().astype(str)+z.b;print("events (coin within 60 s)",z.ev.nunique(),cl(z,"ev"))
pay=lambda z,W,c="top20",n=20:np.minimum(W/n,.5*z.under)*z.net/100*z[c]
use=I.index[I.pairs>=20]
for W in(1000,10000):
    x=pay(z,W).groupby(z.m).sum().reindex(use).fillna(0)/I.days[use]*30.4/W*100;h=x.groupby(x.index.str[:4]+np.where(x.index.str[5:].astype(int)<=6,"a","b"));print(W,"by half",h.mean().round(2).to_dict(),"median",round(x.median(),2),"trim best 3",round(x.sort_values()[:-3].mean(),2))
    for q in("USDC","FDUSD","TUSD"): y=(pay(z,W)*(z.q==q)).groupby(z.m).sum().reindex(use).fillna(0);print("   share",q,round(y.sum()/pay(z,W)[z.m.isin(use)].sum(),2),end="")
    print()
print("still price: busy moved 2s->fill",np.percentile(z.F0/z.F2-1,[1,5,10,25,50]).round(4))
