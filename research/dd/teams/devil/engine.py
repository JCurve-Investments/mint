import sys; sys.path.insert(0,"/tmp/work/devil"); from mine import *
import importlib; sys.path.insert(0,"/home/user/mint/research/dd"); import dd
M=dd.real(); b=dd.account(M,dd.mint(M)); s=rawbtc(); q=pd.Series(M.p6,M.t6); d=(s/q-1).abs(); print("btc diff max",d.max(),"n>.1%",(d>1e-3).sum(),d.idxmax())
g=pd.read_parquet(R+"dd/gold_day.parquet"); gd=g.px[g.dec==True]
for src in("GCF","GLD"):
    x=rawgold(src); y=x.pct_change(); z=gd.pct_change()
    for l in(0,1): a=pd.Series(z.values,z.index-pd.Timedelta(days=l)); j=pd.concat([a,y],axis=1).dropna(); print(src,"shift",l,"corr",round(j.corr().iloc[0,1],3),len(j))
    print(src,"yearly growth", cagr(0*np.zeros(3)), (x[:"2025-06-27"].iloc[-1]/x["2015-10-01":].iloc[0]), gd.iloc[-1]/gd["2015-10-02":].iloc[0])
W,V=btcbooks(s); w0=dd.btc_hold(M); print("wb diff mean",np.abs(W.mean(axis=1).values-w0).mean(), W.mean(axis=1).values[290:].mean(), w0[290:].mean())
print("dd   ",st(b),st(b["2020":"2025-06-26"]))
for src in("GCF","GLD"):
  for l in(0,1):
    G=goldbook(rawgold(src)); r=sim(s,W,V,G,goldlate=l); print("mine",src,"goldlate",l,st(r),st(r["2020":"2025-06-26"]),"daily corr with dd",round(r.corr(b),4)); r.to_frame("r").to_parquet(f"/tmp/work/devil/mint_{src}_{l}.parquet")
# dd with gold moved a day earlier: the true date
import copy; M2=dd.real(); L=dd.gold_long(); pg=np.r_[M2.pg[1:],M2.pg[-1]]; de=np.r_[M2.dec[1:],False]
wg=dd.gold_hold(M); c=dict(wb=w0,wg=np.r_[wg[1:],wg[-1]]); vg=dd.gold_vol; M3=copy.copy(M); M3.pg=pg; M3.dec=de; x=dd.gold_vol(M); dd.gold_vol=lambda m,half=20: np.r_[x[1:],x[-1]]
y=dd.account(M3,c); print("dd, gold on its true day",st(y),st(y["2020":"2025-06-26"])); y.to_frame("r").to_parquet("/tmp/work/devil/dd_goldfix.parquet"); dd.gold_vol=vg
P=dd.account(M,dd.mint(M),parts=True); Q=pd.DataFrame(dict(b=P.btc,g=P.gold)); print("corr btc/gold same row",Q.corr().iloc[0,1],"true date",Q.b.corr(Q.g.shift(-1)), "raw", P.rb.corr(P.rg), P.rb.corr(P.rg.shift(-1)), "both down pts", 100*(P.btc+P.gold)[(P.btc<0)&(P.gold<0)].sum(), 100*(P.btc+P.gold.shift(-1))[(P.btc<0)&(P.gold.shift(-1)<0)].sum())
