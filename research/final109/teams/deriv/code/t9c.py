from cm import *
K=pd.read_parquet("out/t9b.parquet");ix=pd.date_range("2012-02-03",END-D)
def day(e):return e.dropna().reindex(pd.date_range(e.dropna().index[0],END-D)).fillna(0)
tb7=0
c=K[["BTCY-B.TO","ETHY-B.TO"]].mean(axis=1).dropna();g=K["HGY.TO"].dropna();O={}
for n,e in dict(crypto=c,gold=g).items():
    x=day(e);o=J(x,x,x,"fund_"+n);O[n]=(o["eq_pp"],o["se"]);print(n,{k:o[k] for k in("eq_pp","se","hi","window","capital_share")})
print("VO-SELL pooled",S.pool([(-.05,.71),O["crypto"]]),S.shrink(*S.pool([(-.05,.71),O["crypto"]])))
# MI1-D6: equal risk trend, gold calls, coin calls; coin part now from real funds
import itertools
a=pd.read_parquet(f"{RAW}/r153_risk/acc_MI1-D6.parquet");print(a.columns.tolist(),a.shape)
