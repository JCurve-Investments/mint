"""The wealth-sharing learners. X: days x experts (F first) or worlds x days x experts, daily total returns."""
import numpy as np
from numba import njit
START=np.array([.9,.025,.025,.025,.025]); A_=1/3650; KCUSH=5.; COST=.001; FLOOR=.9
@njit(cache=True)
def run(X,start,a,floor,kc,cost,extra,ex_on):
    """X n x m. a = part of all money going back to the start spread each day. floor>0: money outside F at most kc*(1-floor*F/W).
    extra n x m: the day's log gain of each share on the other markets x witnesses; enters the weights after the day. Returns daily returns, share of each expert at the start of the day, lowest W/F."""
    n,m=X.shape; w=start.copy(); h=start.copy(); R=np.zeros(n); H=np.zeros((n,m)); WF=1.; low=1.
    for t in range(n):
        g=w.copy()
        if floor>0:
            out=1-g[0]; mx=max(0.,min(1.,kc*(1-floor/WF)))
            if out>mx:
                for i in range(1,m): g[i]*=mx/out
                g[0]=1-mx
        c=0.
        if t:
            for i in range(m): c+=abs(g[i]-h[i])
            c*=.5*cost
        r=-c
        for i in range(m): r+=g[i]*X[t,i]
        R[t]=r; H[t]=g; WF*=(1+r)/(1+X[t,0]); low=min(low,WF)
        for i in range(m): h[i]=g[i]*(1+X[t,i]); w[i]=w[i]*max(1+X[t,i],1e-9)*(np.exp(extra[t,i]) if ex_on else 1.)
        h/=h.sum(); w/=w.sum()
        if a>0:
            for i in range(m): w[i]=(1-a)*w[i]+a*start[i]
    return R,H,low
Z=np.zeros((1,1))
def share(X): return run(X,START,0.,0.,KCUSH,COST,Z,False)
def track(X): return run(X,START,A_,0.,KCUSH,COST,Z,False)
def floor(X): return run(X,START,A_,FLOOR,KCUSH,COST,Z,False)
def pooled(X,extra): return run(X,START,A_,FLOOR,KCUSH,COST,extra,True)
LAM=np.array([0,1,2,4,8.]); BSTART=np.r_[.9,np.full(5,.02)]
@njit(cache=True)
def _bet(f,c,lam,start,a,floor,kc,cost,ex,wit):
    """F and T-bills + k x (T-bills - F's excess). Net this is one number: the part of the money in F, 0 to 1. ex: mean F excess on other markets that day, wit witnesses"""
    n=len(f); m=len(lam); w=start.copy(); R=np.zeros(n); K=np.ones(n); WF=1.; low=1.; h=1.
    for t in range(n):
        k=w[0]
        for i in range(m): k-=w[i+1]*lam[i]
        k=max(0.,min(1.,k))
        if floor>0: k=max(k,1-max(0.,min(1.,kc*(1-floor/WF))))
        r=k*f[t]+(1-k)*c[t]-(cost*abs(k-h) if t else 0.); h=k; R[t]=r; K[t]=k; WF*=(1+r)/(1+f[t]); low=min(low,WF); e=f[t]-c[t]
        w[0]*=(1+f[t])*(np.exp(wit*np.log(max(1+ex[t],1e-9))) if wit>0 else 1.)
        for i in range(m): w[i+1]*=max(1+c[t]-lam[i]*e,1e-9)*(np.exp(wit*np.log(max(1-lam[i]*ex[t],1e-9))) if wit>0 else 1.)
        w/=w.sum()
        if a>0:
            for i in range(m+1): w[i]=(1-a)*w[i]+a*start[i]
    return R,K,low
O_=np.zeros(1)
def bet(X,ex=None,a=A_,fl=FLOOR):
    return _bet(X[:,0],X[:,1],LAM,BSTART,a,fl,KCUSH,COST,np.zeros(len(X)) if ex is None else ex,0. if ex is None else 5.)
