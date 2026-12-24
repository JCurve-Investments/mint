from runs import *
def late(name,part,k):
    S=[dict(z) for z in STRAT[name]]
    for s in S:
        if s["a"]=="gold" and s.get("w") is None and part=="gold":
            w=GOLDTM[s["tm"]]; w=w[~w.index.duplicated()]; s["w"]=pd.Series(w.shift(k).values,w.index).dropna()
        if s["a"]=="btc" and part=="btc": s["w"]=pd.Series(s["w"].values,s["w"].index+D*k)
    return ledger(S,c=AUD,orders=False)["stats"]
for n in ("Original MINT","Hybrid MINT"):
    for p in ("gold","btc"):
        for k in (0,1): st=late(n,p,k); print(n,p,"later by",k,{x:round(float(st[x]),2) for x in ("cagr","sharpe","maxdd")})
for h in (1,): 
    for z in (0,1): r=ledger(STRAT[BEST],carry=True,c={},rebalance="D",delay=z,orders=False); print("daily delay",z,r["stats"]["cagr"])
