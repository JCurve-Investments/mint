from acct import *
import acct, sys, pickle
from multiprocessing import Pool
GOLDTM.update(replay_gold=tm("gold","replay_gold"), replay_hybrid_gold=tm("gold","replay_hybrid_gold"))
STRAT["Hybrid MINT"][0]["w"]=tm("btc","replay_hybrid_btc",-1)
BEST="Best MINT (version 1, four parts)"
AUD=dict(real=0.,ghold=.004,setup=.0027)             # published charges plus what was left out: gold fund fee .4%, buying and selling the hedged holding
SET=dict(A=dict(bf=.0005,bs=.0002,bv=0.,gf=.0002,gs=.0003,gv=0.,real=1.,upkeep=.008,setup=.0027,ghold=.001,tbless=.0025-.0025),
 B=dict(bf=.00059,bs=.00041,bv=0.,gf=.0007,gs=.0005,gv=0.,f_long=.075,f_short=.05,upkeep=.025,setup=.0111,ghold=.008,tbless=.0025),
 C=dict(bf=.001,bs=.001,bv=0.,gf=.0025,gs=.0007,gv=0.,f_long=.135,f_short=0.,upkeep=.045,setup=.018,ghold=.01,tb=0.))
def one(j):
    k,s,kw=j; car=s.startswith("Version") or s==BEST; kw=dict(kw); car=kw.pop("carry",car); r=ledger(STRAT[s] if "S" not in kw else kw.pop("S"),carry=car,**kw); r.pop("L"); return k,s,r
J=[]
for s in STRAT:
    J+=[(("base",),s,dict()),(("aud",),s,dict(c=AUD)),(("gross",),s,dict(mult=0.,c=dict(f_long=0,f_short=0,upkeep=0,tb=0)))]
    J+=[(("x",m),s,dict(c=AUD,mult=m,orders=False)) for m in (2.,3.)]+[(("bad",m),s,dict(c=AUD,mult=m,slipmult=2.,delay=1,miss=.1,orders=False)) for m in (1.,2.,3.)]+[(("set",z),s,dict(c=SET[z],orders=False)) for z in SET]
    J+=[(("reb",z),s,dict(rebalance=z,orders=False)) for z in ("D",None)]
for s in ("Basic trend rules","Version 1, one decision a day",BEST,"Buy and hold half and half"):
    for a,b in (("2016-01-01","2025-07-01"),("2016-01-01","2020-01-01")): J+=[(("win",a,b),s,dict(start=a,end=b,orders=False)),(("wina",a,b),s,dict(start=a,end=b,c=AUD,orders=False))]
J+=[(("noc",),BEST,dict(carry=False)),(("noc_tb",),BEST,dict(carry=False,c=AUD|dict(btc_cash=1.,setup=0.,tbless=0.))),(("fund_real",),BEST,dict(c=dict(real=1.),orders=False)),(("ghold",),BEST,dict(c=dict(ghold=.004),orders=False)),(("setup",),BEST,dict(c=dict(setup=.0027),orders=False))]
J+=[(("delay",h),BEST,dict(delay=h,orders=False)) for h in (1,2,3,6)]+[(("miss",m,q),BEST,dict(miss=m,seed=q,orders=False)) for m in (.05,.1,.25) for q in range(6)]
if __name__=="__main__":
    with Pool(2) as p: R={(k,s):r for k,s,r in p.map(one,J,chunksize=2)}
    pickle.dump(R,open("runs.pkl","wb"))
    f=lambda r:"%.2f end %.0f arith %.1f sh %.2f dd %.1f/%.1f to b%.1f g%.1f rule %d+%d reb %d"%(r["stats"]["cagr"],r["end"],r["stats"]["arith"],r["stats"]["sharpe"],r["stats"]["maxdd"],r["stats"]["maxdd6h"],r["turnover"]["btc"],r["turnover"]["gold"],r["items"]["btc"]["rule"],r["items"]["gold"]["rule"],r["items"]["btc"]["reb"]+r["items"]["gold"]["reb"])
    print("max gaps",max(abs(r["gap_ledger"]) for r in R.values()),max(abs(r["gap_realised"]) for r in R.values()))
    for (k,s),r in R.items(): print(k,"|",s,"|",f(r))
