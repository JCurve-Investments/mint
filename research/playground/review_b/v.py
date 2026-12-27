"""Own code of review B. Bitcoin rule from the BRIEF's words; not taken from rules.py."""
import sys; sys.dont_write_bytecode=True
import numpy as np
from numba import njit
@njit(cache=True)
def book(q,look,f1,c1,brake,usema,usesize,ppy=365.,tgt=.4,strict=False,lag=0,k=1.):
    """daily prices q -> holding decided at each close. strict: every resize must exceed .20 (words of the brief); else a halving acts at once"""
    n=len(q); H=np.zeros(n); V=np.zeros(n); a20=.5**(1/20); a5=.5**(1/5); s20=s5=-1.; e=pk=1.; h=0.; pb=pm=1.; cs=np.zeros(n+1)
    for i in range(n): cs[i+1]=cs[i]+q[i]
    for i in range(n):
        if i>0:
            r=q[i]/q[i-1]-1; l=np.log(q[i]/q[i-1])**2
            if s20<0: s20=s5=l
            else: s20=a20*s20+(1-a20)*l; s5=a5*s5+(1-a5)*l
            e*=1+h*r; pk=max(pk,e)
        if i<look or i<2: continue
        v=s20**.5; V[i]=v; vv=max(v,s5**.5) if c1 else v; m=q[i]/q[i-look]-1
        b=.5 if e<(1-brake)*pk else 1.; t=1.
        if usema and i>=199 and q[i]<(cs[i+1]-cs[i-199])/200: t=.5
        w=0.
        if m>0 and vv>0:
            w=min(tgt/(vv*ppy**.5),1.) if usesize else 1.
            if f1: w*=min(m/(v*look**.5),1.)
            w=min(w*b*t,.85)
        go=abs(w-h)>.2 or (w==0 and h>0)
        if not strict: go=go or (h==0 and w>0) or b!=pb or t!=pm
        if go: h=w
        pb=b; pm=t; H[i]=h
    return H,V
def four(p6,**k):
    """p6 prices every 6 hours; mean holding of four books at each step, swing"""
    n=len(p6); W=np.zeros(n); V=np.zeros(n); a=dict(look=30,f1=False,c1=False,brake=.15,usema=True,usesize=True)|k
    for j in range(4):
        H,v=book(p6[j::4],**a); idx=(np.arange(n)-j)//4; ok=idx>=0; W[ok]+=H[idx[ok]]/4; V[ok]+=v[idx[ok]]/4
    return W,V
def btc_excess(p6,W,V,fund=.03,cost=1.):
    """daily excess return of the Bitcoin half (share of the account), holding at step i earns i->i+1"""
    r=p6[1:]/p6[:-1]-1; w=W[:-1]; dw=np.abs(np.diff(np.r_[0,w])); x=.5*(w*r-w*fund/1460-cost*dw*(.0008+.02*V[:-1])); m=len(x)//4*4; return x[:m].reshape(-1,4).sum(1)
def cagr(x): return 100*np.expm1(np.log1p(x).mean(-1)*365)
def fall(x): c=np.cumsum(np.log1p(x),-1); pk=np.maximum(np.maximum.accumulate(c,-1),0); return 100*(1-np.exp((c-pk).min(-1)))
def eq(x,y,f,loan=True):
    """gain of x over y at y's swing (loan), or both at the smaller swing (no loan)"""
    s=(y-f).std(-1,keepdims=True)/(x-f).std(-1,keepdims=True)
    if loan: return cagr(f+s*(x-f)-np.maximum(s-1,0)*.015/365)-cagr(y)
    return cagr(f+np.minimum(s,1)*(x-f))-cagr(f+np.minimum(1/s,1)*(y-f))
def cb(n,B,L,seed=5):
    g=np.random.default_rng(seed); k=n//L+1; return ((g.integers(0,n,(B,k))[:,:,None]+np.arange(L))%n).reshape(B,-1)[:,:n]
