"""Barrier 15. What return goes with a limit on the yearly loss? Simulation from MINT's own days, mean cut to the plan. Not evidence of profit."""
import numpy as np,pandas as pd
E=[pd.read_csv(f'/home/user/mint/research/bottle2/base_{k}.csv',parse_dates=[0],index_col=0) for k in('btc','gold')]; i=E[0].index.intersection(E[1].index); b=(E[0].e1+E[1].e1).loc['2015-10':'2025-06-30']/2; b=b.reindex(pd.date_range('2015-10-01','2025-06-30')).fillna(0).values; rng=np.random.default_rng(5); TB=.04
def paths(plan,n=3000,Y=10,k=60):
    m=Y*365; s=rng.integers(0,len(b)-k,(n,m//k+1)); R=np.concatenate([b[s+j][:,:,None] for j in range(k)],2).reshape(n,-1)[:,:m]; R=R-b.mean()+np.log(1+plan)/365+b.var()/2
    J=rng.random((n,m))<.019/365; return np.where(J,R-.06,R)   # exchange failure: 6% of the account in one day, 1.9% a year
tb=(1+TB)**(1/365)-1
for plan in(.14,.10):
    R=paths(plan)
    def show(nm,X):
        W=np.cumprod(1+X,1); dd=(1-W/np.maximum.accumulate(np.c_[np.ones(len(W)),W],1)[:,1:]).max(1); yr=np.c_[W[:,364],W[:,729::365]/W[:,364:-365:365]]-1; print(f'plan {plan:.0%} {nm:34s} return {np.exp(np.log(W[:,-1]).mean()/10)-1:.1%} typical ten-year fall {np.median(dd):.1%} losing years {(yr<0).mean():.1%} worst year in ten (typical) {np.median(yr.min(1)):.1%} worst 1 in 100 years {np.quantile(yr,.01):.1%}')
    show('full MINT',R)
    for f in(.52,.25,.1): show(f'fixed {f:.0%} MINT, rest T-bills',f*R+(1-f)*tb)
    for L in(.0,.01,.03,.05,.10):  # never end the year under -L: money at risk = distance to a floor that grows to (1-L) by year end
        for mult in(4,):
            X=np.zeros_like(R); W=np.ones(len(R))
            for t in range(R.shape[1]):
                d=t%365
                if d==0: F0=W*(1-L)
                fl=F0*(1+tb)**(-(365-d)); e=np.clip(mult*(W-fl)/W,0,1); X[:,t]=e*R[:,t]+(1-e)*tb; W=W*(1+X[:,t])
            show(f'yearly floor -{L:.0%}',X)
