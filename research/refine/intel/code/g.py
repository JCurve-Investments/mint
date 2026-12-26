"""Small sums: spread by minute, platform halts against Bitcoin's range, causality and planted checks of the range forecast, reserve money."""
from feat import *
O={}; T=pd.read_parquet(D+"tick.parquet"); rel=np.concatenate(list(relmin().values()))
for s,g in T.groupby("s"):
    nr=g.t.apply(lambda t:np.any((t>=rel)&(t<rel+3))).values if len(rel) else 0; O["spread "+s]=dict(mean_bp=g.sp.mean(),median_bp=g.sp.median(),p99_bp=g.sp.quantile(.99),release_minutes_bp=float(g.sp[nr].mean()) if nr.any() else None,n_release=int(nr.sum()),at_best_usd=g.usd.median(),best_10pct_minutes_bp=g.sp.quantile(.1)); print(s,clean(O["spread "+s]))
d,S,F,Y,cd=build(); P=forecast(F,Y,d,BASE); z=np.load(D+"scores.npz")
rk=pd.Series(F["r24"][:,0],d).rolling(365,min_periods=60).rank(pct=True); EV=dict(FCoin="2020-02-17",OKEx="2020-10-16",Cred="2020-10-28",Thodex="2021-04-21",Celsius="2022-06-13",Babel="2022-06-17",CoinFLEX="2022-06-23",Voyager="2022-07-01",Vauld="2022-07-04",Zipmex="2022-07-20",ZB="2022-08-02",Hotbit="2022-08-10",FTX="2022-11-08",BlockFi="2022-11-10",AAX="2022-11-13",Genesis="2022-11-16",JPEX="2023-09-17",WazirX="2024-07-18")
r=pd.Series({k:rk.asof(pd.Timestamp(v)-pd.Timedelta("1D")) for k,v in EV.items()}); O["Bitcoin range rank the day before a halt"]=dict(all=r.round(2).to_dict(),above_half=float((r>.5).mean()),top_fifth=float((r>.8).mean())); print(r.round(2).to_dict(),(r>.5).mean(),(r>.8).mean())
# later prices changed must not move earlier forecasts
t0=pd.Timestamp("2023-01-01")
def alt(idx,A):
    A={k:v.copy() for k,v in A.items()}; m=np.asarray(idx>t0); f=np.exp(np.cumsum(np.random.default_rng(0).normal(0,.02,m.sum())))[:,None]
    for k in ("o","h","l","c","mh"): A[k][m]*=f
    A["h"][m]*=1.02; return A
d2,_,F2,Y2,_=build(alt); P2=forecast(F2,Y2,d2,BASE); e=d<=t0; O["causal: largest change of earlier forecasts"]=float(np.nanmax(np.abs(P2[e]-P[e]))); print("causal",O["causal: largest change of earlier forecasts"],"later changed by",float(np.nanmax(np.abs(P2[~e]-P[~e]))))
# planted and none: made-up rises whose width follows / ignores the score
rg=np.random.default_rng(3); jn=[S.index(s) for s in NEW]; te=d>="2021-01-01"; s2=np.exp(.5*P)[te][:,jn]; s1=np.exp(F["ew"])[te][:,jn]; ok=np.isfinite(s2)&np.isfinite(s1); com=rg.standard_t(4,(ok.shape[0],1)); q=np.abs(.7*com+.7*rg.standard_t(4,ok.shape))
def cash(y,s): m=np.quantile(y/s,.999); return m*s.mean()
for nm,y in (("width follows the forecast",q*s2*2),("width has nothing to do with it",q*.05)): O["made-up: "+nm]=float(1-cash(y[ok],s2[ok])/cash(y[ok],s1[ok])); O["made-up v constant: "+nm]=float(1-cash(y[ok],s2[ok])/cash(y[ok],np.ones(ok.sum()))); print(nm,"saving v own swing",O["made-up: "+nm],"v constant",O["made-up v constant: "+nm])
# reserve in 12 coins: income per unit of money = funding/(1+cash share)
f=json.load(open(OUT+"a2.json"))["frontier 12 coins"]; g=lambda k,c:1/(1+f[k][c]/100)
for c in ("0 a year","0.5 a year","1 a year"): O["12-coin reserve, coin share of the money at closings "+c]={k:g(k,c) for k in f}; print(c,{k:round(g(k,c),3) for k in f},"now .75")
save("g",O)
