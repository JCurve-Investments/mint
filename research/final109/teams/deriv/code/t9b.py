"""Funds that really sell covered calls on coins and gold, against the plain fund of the same kind."""
from cm import *;from yt import y
def wk(s):d=y(s);d.index=(d.index-pd.Timedelta(hours=5)).normalize();return d.adj.dropna()
P=[("BTCY-B.TO","BTCC-B.TO"),("ETHY-B.TO","ETHH-B.TO"),("YBIT","IBIT"),("BTCI","IBIT"),("YETH","ETHA"),("HGY.TO","CGL-C.TO"),("IGLD","IAU")];K={};O={}
for a,c in P:
    A_,C_=wk(a),wk(c);z=pd.concat([A_,C_],axis=1,keys=["a","b"]).dropna().resample("W-FRI").last().pct_change(fill_method=None).dropna();be=float(np.cov(z.a,z.b)[0,1]/z.b.var());e=z.a-be*z.b;K[a]=e;q=tstat(5200*e,np.arange(len(e))//8);sd=e.std()*52**.5;O[a]=dict(alpha=q["value"],se=q["se"],beta=be,weeks=len(z),sr=e.mean()/e.std()*52**.5,resid_risk=100*sd,fund_total=100*((1+z.a).prod()-1),plain_total=100*((1+z.b).prod()-1));print(a,r4({k:float(v) for k,v in O[a].items()}))
x=pd.concat([K["BTCY-B.TO"],K["ETHY-B.TO"]],axis=1).mean(axis=1).dropna();print("PRIMARY two Canadian funds % a year",r4(tstat(5200*x,np.arange(len(x))//8)),res.sr(x,ppy=52))
g=K["HGY.TO"];print("gold HGY",r4(tstat(5200*g,np.arange(len(g))//8)),res.sr(g,ppy=52))
pd.DataFrame(K).to_parquet("out/t9b.parquet")
