from runs import *
t=dict(gf=.0005,real=0.,tb=0.)
for s in ("Original MINT","Hybrid MINT"):
    for w in (0,1):
        S=[dict(STRAT[s][w],share=1.)]; fl=.0887 if w==0 else 0.
        c=dict(gf=.0005,tb=0.,f_long=fl,f_short=fl,ghold=.05 if w else 0.)
        r=ledger(S,c=c,rebalance="D",orders=False); print(s,S[0]["a"],{k:round(v,2) for k,v in r["stats"].items()})
