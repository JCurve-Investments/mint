"""REVIEW-B, own engine. The bench is used to load prices and to cross-check only. Cut at 30 June 2025."""
import os,sys,json; os.environ.setdefault('E8_RAW','/tmp/e8/raw'); sys.dont_write_bytecode=True
os.environ.setdefault('NUMBA_CACHE_DIR','/tmp/run/review_b/nb')
sys.path.insert(0,'/home/user/mint/research/refine/bench')
import numpy as np, pandas as pd, dd as D
from numba import njit
OUT='/home/user/mint/research/refine/review/b/out/'; clean=D.clean
def save(n,o): json.dump(clean(o),open(OUT+n+'.json','w'),indent=1)
def mdd(x): e=np.r_[1.,np.cumprod(1+np.asarray(x,float))]; return float((1-e/np.maximum.accumulate(e)).max())
def cagr(x): x=np.asarray(x,float); return float(np.expm1(np.log1p(x).mean()*365))
def ew(r,half=20.):
    l=.5**(1/half); v=np.empty(len(r)); x=np.nan
    for i,q in enumerate(r):
        if q==q: x=q*q if x!=x else l*x+(1-l)*q*q
        v[i]=x
    return np.sqrt(v)
def book(px,ma=0,fix=False,band=.2,cap=.85,brake=(.15,.5),look=30,target=.4,ppy=365):
    """one book on daily prices: holding, locked out (wants in, holds nothing), brake on, below average, trend on"""
    px=np.asarray(px,float); n=len(px); r=np.r_[np.nan,px[1:]/px[:-1]-1]; v=ew(r)*ppy**.5; m=pd.Series(px).rolling(ma).mean().values if ma else np.full(n,np.nan); w=np.zeros(n); L=w.copy(); B=w.copy(); U=w.copy(); S=w.copy(); h=0.; eq=pk=1.; was=False
    for t in range(n):
        if t: eq*=1+h*r[t]; pk=max(pk,eq)
        low=bool(m[t]==m[t] and px[t]<m[t]); b=eq<(1-brake[0])*pk; on=t>=look and px[t]>px[t-look]; x=0.
        if on: x=min(min(target/v[t],1.)*(.5 if low else 1.)*(brake[1] if b else 1.),cap)
        if abs(x-h)>band or (x==0 and h>0) or (ma and low!=was and x!=h) or (fix and h==0 and x>0): h=x
        was=low; w[t]=h; L[t]=on and h==0; B[t]=b; U[t]=low; S[t]=on
    return w,L,B,U,S
def blocks(n,B=2000,L=91,seed=3): g=np.random.default_rng(seed); return ((g.integers(0,n,(B,n//L+1))[...,None]+np.arange(L))%n).reshape(B,-1)[:,:n]
def paired(a,b,c):
    a,b,c=(np.asarray(z,float) for z in(a,b,c)); k=(a-c).std()/(b-c).std(); d=(a-c)-k*(b-c); J=blocks(len(d)); return dict(raw=36500*(a-b).mean(),raw_se=36500*(a-b)[J].mean(1).std(),equal_risk=36500*d.mean(),se=36500*d[J].mean(1).std())
