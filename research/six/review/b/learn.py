"""Best possible learner on a known two-state problem: engine with reward .85 that dies (reward 0, or -.5) at a yearly rate; Bayes filter on daily Gaussian results. Swing 24% (Bitcoin half).
Everything known to the learner except whether it is dead: an upper bound for real learners."""
import numpy as np
from numba import njit,prange
@njit(parallel=True)
def sim(n,T,die,S,S1,h,cut,seed,mode,vol):
    # mode 0: hold 1 if p>=cut else 0. mode 1: hold min(1,p*1). returns yrs to notice, plain loss while alive, share of alive time out
    late=np.empty(n);out=np.zeros(n);ret=np.zeros(n);after=np.zeros(n); first=np.zeros(n)
    for i in prange(n):
        np.random.seed(seed+i); L=0.;q=1/365.;s=q**.5; k=np.nan;big=False;lam=h*q; p=1.
        for t in range(T):
            hold=(1. if p>=cut else 0.) if mode==0 else p
            alive=t<die; mu=S if alive else S1; r=mu*s+np.random.randn()      # daily in daily sd
            if alive: out[i]+=1-hold; first[i]=max(first[i],1. if hold<.5 else 0.)
            else: after[i]+=1-hold
            if not alive and hold<.5 and k!=k: k=(t-die)*q
            # Bayes update dead vs alive
            l=np.exp((S1-S)*s*r-(S1*S1-S*S)*q/2); o=(1-p)/max(p,1e-12)*l; p=1/(1+o); p=p*(1-lam)
        late[i]=k; out[i]*=1/max(die,1)
    return late,out,after,first
n=4000; Y=365
print('SR gap .85->0, hazard (deaths a year), cut: price = share of time out while alive x engine excess .85*24=20.4 pts')
for S1 in(0.,-.5):
  for h in(.02,.05,.1,.2):
    for cut in(.5,.3,.1,.03):
        a,o,_,f=sim(n,30*Y,30*Y,.85,S1,h,cut,1,0,.24); l,o5,_,f5=sim(n,45*Y,5*Y,.85,S1,h,cut,9,0,.24); l=np.where(np.isnan(l),40,l)
        print(f'dead ratio {S1} hazard {h} cut {cut}: yrs to notice median {np.median(l):.1f} mean {l.mean():.1f} | noticed within 3y {100*(l<3).mean():.0f}% | out while alive {100*o.mean():.1f}% = {20.4*o.mean():.2f} pts/yr | false out before year 5: {100*f5.mean():.0f}%')
# wealth sharing: engine .9, cash .025 ... odds
for S,vol in((.85,.24),(.85,.165)):
    print('share learner: growth of engine over cash alive',round(S*vol-vol**2/2,3),'dead',round(-vol**2/2,3),'years for log 36 from the start odds if dead from day 1',round(np.log(36)/(vol**2/2),0),' if dead after 5 good years',round((np.log(36)+5*(S*vol-vol**2/2))/(vol**2/2),0),'best possible bet (gap^2/2)',round(np.log(36)/(S*S/2),1))
# more engines: k independent engines, death shared or not
for k in(1,2,4,8):
    for nm,S in(('shared death',.85*k**.5),):
        l,o5,_,f5=sim(n,45*Y,5*Y,S,0.,.05,.1,9,0,.24); a,o,_,f=sim(n,30*Y,30*Y,S,0.,.05,.1,1,0,.24); print(k,nm,'median yrs',np.nanmedian(l).round(1),'out while alive %',(100*o.mean()).round(1))
# 70/30
rng=np.random.default_rng(0); r=.17/365*1.2+.24/365**.5*rng.standard_normal((2000,3650)); T=.04/365
bal=.7*r+.3*T; wb=np.cumprod(1+bal,1); we=np.cumprod(1+r,1); drift=.7*we+.3*(1+T)**np.arange(1,3651); dr=np.diff(np.log(drift),axis=1); print('70/30 rebalanced equals size .7: difference 0 by algebra; drifting: engine share after ten years median',np.median(.7*we[:,-1]/drift[:,-1]).round(2))
size=np.c_[np.full(2000,.7),.7*we[:,:-1]/drift[:,:-1]]; x=size*r+(1-size)*T; f=lambda x:(x-T).mean()/x.std()*365**.5
print('same ratio? pooled engine',np.mean([f(a) for a in r]).round(2),'70/30 reset',np.mean([f(a) for a in bal]).round(2),'70/30 drift',np.mean([f(a) for a in x]).round(2),'lowest mix/engine wealth drift',(drift/we).min().round(2),'reset',(wb/we).min().round(2))
