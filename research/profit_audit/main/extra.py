from runs import *
# separate accounts per market, uncertainty, results by year
for s in STRAT:
    car=s.startswith("Version") or s==BEST
    for a in ("btc","gold"):
        S=[dict(z,share=z["share"]*2) for z in STRAT[s] if z["a"]==a]
        c=AUD|dict(tb=2. if a=="gold" else 0.,setup=0.)
        r=ledger(S,c=c,orders=False); print("own $10,000 account, no funding book |",s,a,{k:round(float(v),2) for k,v in r["stats"].items()},round(r["end"]))
def boot(x,B=5000,L=91,seed=5):
    n=len(x); g=np.random.default_rng(seed); C=np.r_[0,np.cumsum(np.log1p(x))]; i=g.integers(0,n-L+1,(B,n//L)); m=(C[i+L]-C[i]).sum(1)/(n//L*L); return np.round(100*(np.exp(np.percentile(m*365,[5,50,95]))-1),1)
R=pickle.load(open("runs.pkl","rb"))
for k in ((("aud",),BEST),(("wina","2016-01-01","2025-07-01"),BEST)): d=R[k]["daily"].pct_change().dropna(); print(k,"90% range",boot(d.values)); print({y:round(100*float(np.prod(1+v)-1),1) for y,v in d.groupby((d.index-pd.Timedelta(hours=1)).year)})
b=R[("aud",),BEST]["daily"].pct_change().dropna()
for s in STRAT:
    d=R[("aud",),s]["daily"].pct_change().dropna(); z=d*b.std()/d.std(); print(s,"scaled to the same risk %.1f"%STATS(z.values)["cagr"], "excess-of-T-bill sharpe %.2f"%((d-G.ir.reindex(d.index,method="ffill")).mean()/d.std()*365**.5), "diff to best, points a year %.1f"%(36500*(z-b).mean()))
    q=(z-b).values; n=len(q); C=np.r_[0,np.cumsum(q)]; i=np.random.default_rng(1).integers(0,n-91+1,(5000,n//91)); print("    error",round(36500*float(((C[i+91]-C[i]).sum(1)/(n//91*91)).std()),1))
r=R[("aud",),BEST]; print(json.dumps({k:r[k] for k in ("end","cash","positions","realised","unrealised","items","turnover","gap_ledger","gap_realised","stats")},indent=0,default=float))
print(r["orders"].groupby(["asset","reason","side"]).size()); o=r["orders"]; print("order size",o[o.asset=="btc"].notional.describe().round(0).to_dict())
