"""Own rebuild. Stationary bootstrap (random length blocks, wrap-around); past lowered three ways: every day alike; reweighting which stretches are drawn (tilt); winners shrunk."""
import numpy as np,pandas as pd,sys
from numba import njit,prange
H='/home/user/mint/research/bottle2/'; I=pd.date_range('2015-10-01','2025-06-30')
b,g=[pd.read_csv(H+f'base_{a}.csv',index_col=0,parse_dates=True) for a in('btc','gold')]
tb=b.tb.reindex(I).ffill().fillna(0.)
def half(x):
    idle=1-x.held.clip(0,1); return (x.e1-idle*x.tb).reindex(I).fillna(0.).values,idle.reindex(I).ffill().bfill().values
xb,ib=half(b); xg,ig=half(g); L=len(I)
@njit(parallel=True)
def draw(n,T,mean,P,seed,L):
    out=np.empty((n,T),np.int32)
    for i in prange(n):
        np.random.seed(seed+i); k=0
        for t in range(T):
            if t==0 or np.random.random()<1/mean: k=np.searchsorted(P,np.random.random()*P[-1])
            else: k=(k+1)%L
            if k>=L:k=L-1
            out[i,t]=k
    return out
@njit(parallel=True)
def paths(ix,d,m):
    n,T=ix.shape; Y=np.empty((n,T//365)); F=np.empty(n); R=np.empty(n)
    for i in prange(n):
        w=1.;pk=1.;f=0.;a=1.
        for t in range(T):
            w*=1+d[ix[i,t]]+m[i]/365
            if w>pk:pk=w
            if 1-w/pk>f:f=1-w/pk
            if t%365==364: Y[i,t//365]=w/a-1;a=w
        F[i]=f;R[i]=w**(365/T)-1
    return Y,F,R
class W:
    def __init__(s,mean=91,gold=.06,both=.14,sd=5.8,way='all',n=20000,seed=5,xb=xb,xg=xg,ib=ib,ig=ig):
        s.ib,s.ig=ib,ig; f=.5*(xb+xg); v=lambda x:x.var()*365; T0=.02
        mg=np.log1p(gold)+v(xg)/2-ig.mean()*T0; mb=2*(np.log1p(both)+v(f)/2-.5*mg-.5*(ig.mean()+ib.mean())*T0)
        P=np.ones(L); s.n=n
        if way=='tilt':   # weights on 91-day stretches starting at each day
            S=lambda x:np.lib.stride_tricks.sliding_window_view(np.r_[x,x[:mean]],mean)[:L].sum(1)
            A,B=S(xb),S(xg); ta=np.array([mb,mg])*mean/365; th=np.zeros(2)
            for _ in range(200):
                w=np.exp(th[0]*A+th[1]*B); w/=w.sum(); e=np.array([w@A,w@B])-ta
                C=np.cov(np.c_[A,B].T,aweights=w); th-=np.linalg.solve(C,e)*.7
            P=w*L; xb0,xg0=xb,xg
        ix=draw(n,3650,mean,np.cumsum(P),seed,L); s.ix=ix
        c=np.bincount(ix.ravel(),minlength=L); c=c/c.sum()
        def sh(x,m):
            if way=='win':
                p=x>0; return np.where(p,x*(1-(x@c-m/365)/(x[p]@c[p])),x)-m/365
            return x-x@c
        s.db,s.dg=sh(xb,mb),sh(xg,mg); s.c=c
        r=np.random.default_rng(seed); eb,eg=.31*xb.std()*365**.5,.17*xg.std()*365**.5; k=sd/100/1.14/np.hypot(eb/2,eg/2) if sd else 0
        s.lb,s.lg=mb+k*eb*r.standard_normal(n),mg+k*eg*r.standard_normal(n); s.mb,s.mg=mb,mg; s.z=r.standard_normal(n)
    def run(s,a,q,T=.04,extra=None):
        d=a*s.db+q*s.dg+(a*s.ib+q*s.ig+1-a-q)*T/365; m=a*s.lb+q*s.lg
        if extra is not None: # (weight, series, yearly mean, sd of mean)
            w,x,mu,sd=extra; d=d+w*(x-x@s.c); m=m+w*(mu+sd*s.z)
        Y,F,R=paths(s.ix,d,m); y=Y.ravel()
        return dict(ret=100*np.median(R),lose=100*(y<0).mean(),any10=100*(Y<0).any(1).mean(),avg=-100*y[y<0].mean(),fall=100*np.median(F),f20=100*np.quantile(F,.95))
    def match(s,rb,rg,R=10.05,T=.04,**k):
        lo,hi=.0,3.
        for _ in range(12):
            c=(lo+hi)/2; lo,hi=(c,hi) if s.run(rb*c,rg*c,T,**k)['ret']<R else (lo,c)
        return c,s.run(rb*c,rg*c,T,**k)
def p(l,d): print(f'{l:42s}',' '.join(f'{k} {v:5.1f}' for k,v in d.items()),flush=True)
if __name__=='__main__':
    print('swing b,g,f',[round(100*x.std()*365**.5,1) for x in(xb,xg,.5*xb+.5*xg)],'link d',round(np.corrcoef(xb,xg)[0,1],2),'w',round(np.corrcoef(pd.Series(xb).groupby(np.arange(L)//30).sum(),pd.Series(xg).groupby(np.arange(L)//30).sum())[0,1],2))
    for lab,k in {'base 91 all':{}, 'mean 30':dict(mean=30),'mean 180':dict(mean=180),'mean 365':dict(mean=365),'mean 1':dict(mean=1),'tilt 91':dict(way='tilt'),'tilt 365':dict(way='tilt',mean=365),'win 91':dict(way='win'),'sd 0':dict(sd=0),'plan 7':dict(both=.07,gold=.045),'plan 10.5':dict(both=.105),'plan 21':dict(both=.21),'gold 4.5':dict(gold=.045),'gold 4.5 30d':dict(gold=.045,mean=30),'gold 7.5':dict(gold=.075)}.items():
        w=W(**k); print('##',lab,'mb mg',round(w.mb,3),round(w.mg,3)); p('fused 1',w.run(.5,.5)); c,d=w.match(.5,.5); p(f'fused {c:.2f}',d); c,e=w.match(.23,.41); p(f'split {.23*c:.2f}/{.41*c:.2f}',e); print('    gain',round(e['lose']-d['lose'],1))
    w=W()
    for f in(.25,.4,.52,.7): p(f'menu {f}',w.run(f/2,f/2))
    for a,q in((.17,.30),(.23,.41),(.36,.64),(.23,.23),(.23,0),(.26,.26)): p(f'{a}/{q}',w.run(a,q))
    for T in(.02,.05): p(f'T {T}',w.run(.5,.5,T))
