from runs import *
r=ledger(STRAT[BEST],carry=True,c=AUD); d=r["daily"]; o=r["orders"]
g=o[o.asset=="gold"].groupby("time").units.sum().cumsum().reindex(d.index,method="ffill").fillna(0)*GPX.reindex(d.index).ffill()
for name,fr in (("monthly","MS"),("weekly","W"),("daily","D")):
    k=d.resample(fr).first() if fr!="W" else d[::7]; u=(.375*k/PX.reindex(k.index)).reindex(d.index,method="ffill").bfill(); sp=u*PX.reindex(d.index); c=(d-sp-g)/d
    print(name,"min free cash share %.3f on %s; days below 5%%: %d"%(c.min(),c.idxmin(),(c<.05).sum()))
b=ledger(STRAT[BEST],c=AUD|dict(real=1.),carry=True,orders=False)["daily"].pct_change().dropna(); b3=d.pct_change().dropna()
def cmp(z,b):
    q=(z*b.std()/z.std()-b).values; C=np.r_[0,np.cumsum(q)]; n=len(q); i=np.random.default_rng(1).integers(0,n-90,(5000,n//91)); return round(36500*q.mean(),1),round(36500*float(((C[i+91]-C[i]).sum(1)/(n//91*91)).std()),1)
for s in ("Hybrid MINT","Basic trend rules"):
    for real,bb in ((0.,b3),(1.,b)):
        for car in (False,True):
            z=ledger(STRAT[s],c=AUD|dict(real=real),carry=car,orders=False); print(s,"real" if real else "3%","book" if car else "no book",round(z["stats"]["cagr"],1),round(z["stats"]["sharpe"],2),"minus best at equal risk",cmp(z["daily"].pct_change().dropna(),bb))
