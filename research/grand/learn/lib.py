"""Learners on per-period moments, shared by the made-up worlds and the real panel."""
import numpy as np
P_YEAR=12
LEARN=['frozen','expanding','rolling','forget','mixture','detector']
def moments(X,y):
    """X[T,N,K], y[T,N] (nan = missing) -> A[T,K,K], c[T,K]; every period weighs by its rows."""
    ok=np.isfinite(y); Xo=np.where(ok[...,None],X,0.); yo=np.where(ok,y,0.)
    return np.einsum('tnk,tnj->tkj',Xo,Xo),np.einsum('tnk,tn->tk',Xo,yo)
def solve(A,c,wt,pen,shrink):
    """weights from decayed moments; wt = weight of each past period; shrink = 0 or the t^2 hurdle."""
    k=c.shape[1]; S=np.tensordot(wt,A,1); u=wt@c; tr=np.trace(S)/k
    if tr<=0: return np.zeros(k)
    I=np.linalg.inv(S+pen*tr*np.eye(k)); b=I@u
    if shrink:
        s=(c-A@b)*wt[:,None]; V=I@(s.T@s)@I; t2=b*b/np.maximum(np.diag(V),1e-300); b=b*np.maximum(0,1-shrink/np.maximum(t2,1e-9))
    return b
def fit(kind,A,c,t0,pen=.05,shrink=0,pay=None):
    """W[T,K]: weights usable at period t, from outcomes of periods < t. t0 = first judged period (also frozen's stop)."""
    T,k=c.shape; W=np.zeros((T,k)); start=max(12,min(t0,24))
    if kind=='frozen': W[t0:]=solve(A[:t0],c[:t0],np.ones(t0),pen,shrink); return W
    first=np.zeros(k,int)
    for t in range(start,T):
        if kind=='expanding': w=np.ones(t)
        elif kind=='rolling': w=(np.arange(t)>=t-5*P_YEAR)*1.
        elif kind=='forget': w=.5**((t-1-np.arange(t))/(3*P_YEAR))
        elif kind=='forget1': w=.5**((t-1-np.arange(t))/P_YEAR)
        if kind!='detector': W[t]=solve(A[:t],c[:t],w,pen,shrink); continue
        b=solve(A[:t],c[:t],np.ones(t),pen,shrink)
        for j in range(k):                          # a restarted clue uses only its own later history
            if first[j]:
                b[j]=solve(A[first[j]:t][:,[j]][:,:,[j]],c[first[j]:t][:,[j]],np.ones(t-first[j]),pen,shrink)[0] if t-first[j]>=24 else 0.
            n=36
            if t-first[j]>=n+12 and b[j]!=0:
                g=np.sign(b[j])*c[t-n:t,j]; want=abs(b[j])*A[t-n:t,j,j].sum(); se=g.std()*n**.5
                if g.sum()<want-2*se: first[j]=t; b[j]=0.
        W[t]=b
    return W
def hold(F,v,cost,ref=.10):
    """forecast in volatility units -> holding in risk units; v = period volatility."""
    z=np.clip(F/ref,-2,2); return np.where(np.abs(F)*v<2*cost,0.,z)
def money(H,y,v,cost,live=None):
    """H risk units, y outcome in volatility units: mean over markets of pay in volatility units, net."""
    live=np.isfinite(y) if live is None else live; H=np.where(live,H,0.); d=np.abs(np.diff(H/v,axis=0,prepend=0))*v
    n=np.maximum(live.sum(1),1); return (H*np.where(live,y,0)-d*cost/v).sum(1)/n
def predict(X,W): return np.einsum('tnk,tk->tn',X,W)
def all_holds(X,y,v,cost,t0,pen=.05,shrink=0):
    """holdings of the six learners. Mixture: experts weighted by past net profit, with do-nothing and a restart share."""
    A,c=moments(X,y); O={}
    for k in ['frozen','expanding','rolling','forget','forget1','detector']: O[k]=hold(predict(X,fit(k,A,c,t0,pen,shrink)),v,cost)
    E=['frozen','expanding','forget','forget1']; early=hold(predict(X,fit('expanding',A,c,t0,pen,shrink)),v,cost)
    Hs=[np.where(np.arange(len(y))[:,None]<t0,early,O[e]) if e=='frozen' else O[e] for e in E]+[0*early]
    G=np.stack([money(h,y,v,cost) for h in Hs],1); T=len(y); p=np.ones(len(E)+1)/(len(E)+1); M=np.zeros_like(early); s=G[:,:-1].std()+1e-12
    for t in range(T):
        M[t]=sum(a*h[t] for a,h in zip(p,Hs))
        sd=G[:t+1,:-1]; sd=sd[sd!=0].std() if (sd!=0).sum()>24 else np.inf   # past only
        p=p*np.exp(np.clip(.3*G[t]/sd,-3,3)); p/=p.sum(); q=.02/P_YEAR; p=(1-q)*p+q/len(p)
    O['mixture']=M; O.pop('forget1'); return O
def sharpe(x):
    s=np.std(x); return float(np.mean(x)/s*P_YEAR**.5) if s>1e-12 else 0.
