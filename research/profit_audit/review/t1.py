from runs import *
import tax as TXM, copy
b=STRAT[BEST]
sh=lambda n,r:print(n,{k:round(float(r["stats"][k]),2) for k in ("cagr","sharpe","maxdd")},round(r["end"]),flush=True)
q=lambda s=BEST,car=None,**k: ledger(STRAT[s],carry=(s==BEST or s.startswith("Version")) if car is None else car,orders=k.pop("orders",False),**k)
r=q(c=AUD,orders=True); sh("aud",r)
o=r["orders"]
# cash after buying the spot hold
u=[];
d=r["daily"]; 
from itertools import accumulate
pos={}
import collections
val=[]
g=o[o.asset=="gold"].set_index("time").units.cumsum(); bt=o[o.asset=="btc"].set_index("time").units.cumsum()
g=g[~g.index.duplicated(keep="last")]; bt=bt[~bt.index.duplicated(keep="last")]
gv=(g.reindex(d.index,method="ffill")*GPX.reindex(d.index).ffill()/d); bv=bt.reindex(d.index,method="ffill")*PX.reindex(d.index)/d
print("gold share max %.3f btc trend share max %.3f; free cash after .375 spot and gold min %.3f; cash if trend held as spot too min %.3f; perp gross |b-.375| max %.3f"%(gv.max(),bv.max(),(1-.375-gv).min(),(1-.375-gv-bv).min(),(bv-.375).abs().max()), "avg btc trend share %.3f"%bv.mean(),"spot+trend both cash: b+g max %.3f"%(bv+gv).max())
print("ledger cash_after min share",(o.cash_after/ d.reindex(o.time.dt.normalize()).values).min())
I=lambda r:{a:{k:round(v) for k,v in x.items()} for a,x in r["items"].items()}
print(I(r)); r2=q(c=AUD,car=False); sh("no book, aud",r2); print(I(r2)); r3=q(c=dict(setup=0,ghold=.004),car=True); 
e=r["daily"]; print("hedge alone: funding %.0f upkeep %.0f setup 13.5"%((.375*e*.03/365).sum(),(.5*e*.01/365).sum()))
print("--identical terms")
for s in STRAT:
    if s.startswith("Buy"): continue
    sh(s+" no book",q(s,car=False,c=AUD)); sh(s+" no book + T-bill on idle BTC cash",q(s,car=False,c=AUD|dict(btc_cash=1.)))
    if not (s==BEST or s.startswith("Ver")): sh(s+" WITH funding book",q(s,car=True,c=AUD))
print("--costs"); 
for m in (2,3): sh(f"x{m} incl upkeep,fund,setup",q(mult=m,c=AUD|dict(upkeep=.01*m,ghold=.004*m,setup=.0027*m)))
z=[q(c=AUD,slipmult=2.,delay=1,miss=.1,seed=i)["stats"]["cagr"] for i in range(16)]; print("bad 16 seeds mean %.2f min %.2f max %.2f"%(np.mean(z),min(z),max(z)),np.round(z,1))
sh("1h late",q(c=AUD,delay=1)); sh("daily",q(c=AUD,rebalance="D")); sh("daily 1h",q(c=AUD,rebalance="D",delay=1))
print("--standalone")
for s in STRAT:
    S=[dict(z,share=z["share"]*2) for z in STRAT[s] if z["a"]=="btc"]
    sh(s+" btc as tables.py",ledger(S,c=AUD|dict(setup=0.),half=1.,orders=False)); sh(s+" btc no interest",ledger(S,c=AUD|dict(setup=0.,tb=0.),half=1.,orders=False)); sh(s+" btc T-bill on idle only",ledger(S,c=AUD|dict(setup=0.,tb=0.,btc_cash=1.),half=1.,orders=False))
    S=[dict(z,share=z["share"]*2) for z in STRAT[s] if z["a"]=="gold"]
    sh(s+" gold right (half=1)",ledger(S,c=AUD|dict(setup=0.),half=1.,orders=False)); sh(s+" gold extra.py",ledger(S,c=AUD|dict(setup=0.,tb=2.),orders=False))
