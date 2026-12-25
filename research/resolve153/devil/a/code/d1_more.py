import pandas as pd,numpy as np; from d1_mom import *
P,V,G=(pd.read_pickle(f"{k}.pkl") for k in "PVG"); G=dict(G); c=[m for m in P if G[m]!="share_US"]; g={m:G[m] for m in c}
def sc(x): x=x[x.n>0]; x=x.loc["1985":]; v=x.net.expanding(24).std().shift(1); return x.div(v,axis=0)[24:]
# survivors that later collapsed, drop best contributors; per year of life: shares listed with 10+ yrs; per-country-neutral average of country books
B={k:book(P[q],V[q],{m:k for m in q}) for k in sorted(set(g.values())) if len(q:=[m for m in c if g[m]==k])>=6}
for nm,cost in (("net .05/.5%",0),):
    X=pd.DataFrame({k:sc(x).net for k,x in B.items()}); print("equal-risk average of 16 countries, each neutral:",boot(X.mean(axis=1),12,6),"since 2015",boot(X.mean(axis=1)["2015":],12,6),"positive",(X.mean()>0).sum(),"of",X.shape[1]); print("average link between countries",X.corr().values[np.triu_indices(X.shape[1],1)].mean())
    print("without HK KR IN ZA TW (hard or taxed shorting):",boot(X.drop(columns=[k for k in X if k[-2:] in("HK","KR","IN","ZA","TW")]).mean(axis=1),12,6))
x=book(P[c],V[c],g); y=sc(x); print("turnover a year",x.to[-240:].mean()*12,"spread vol/yr unscaled",x.net[-240:].std()*12**.5, "gross return/yr last 20y",x.gross[-240:].mean()*12)
print("by 5 years",y.net.groupby(y.index.year//5*5).agg(lambda z:round(z.mean()/z.std()*12**.5,2)).to_dict())
# US old split: names in top half / bottom half of final value -> how selection matters in real data
p,v=pd.read_pickle("Pus.pkl"),pd.read_pickle("Vus.pkl")
r=np.log(p.ffill().iloc[-1]/p.apply(lambda s:s.dropna().iloc[0]))/p.notna().sum(); hi=r[r>r.median()].index
for nm,q in (("best half by later growth",hi),("worst half",p.columns.difference(hi)),): z=sc(book(p[q],v[q],{m:"u" for m in q})); print("old US",nm,boot(z.net,12,6))
r=np.log(P[c].ffill().iloc[-1]/P[c].apply(lambda s:s.dropna().iloc[0]))/P[c].notna().sum(); med=pd.Series(g).map(r.groupby(pd.Series(g)).median()); hi=r[r>med].index
for nm,q in (("best half by later growth",hi),("worst half",P[c].columns.difference(hi)),): z=sc(book(P[q],V[q],{m:g[m] for m in q},minn=4)); print("foreign",nm,boot(z.net,12,6))
