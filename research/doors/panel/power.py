"""power of the pooled-health test, made-up rewards only. Pool: yearly noise 1, lasting part with spread tau and half-life hl years"""
import numpy as np
g=np.random.default_rng(1)
def sim(T,tau,hl,mu=.6,n=3000):
    m=int(T*12)+600; ph=.5**(1/(12*hl)); e=g.standard_normal((n,m)); s=np.zeros((n,m)); s[:,0]=tau*e[:,0]
    for t in range(1,m): s[:,t]=ph*s[:,t-1]+tau*(1-ph*ph)**.5*e[:,t]
    r=(mu+s)/12+g.standard_normal((n,m))/12**.5; return r
def link(r,K=36,h=3):
    c=np.cumsum(np.c_[np.zeros(len(r)),r],1); m=r.shape[1]; t=np.arange(600,m-h,h); X=c[:,t]-c[:,t-K]; Y=c[:,t+h]-c[:,t]; X=X-X.mean(1,keepdims=True); Y=Y-Y.mean(1,keepdims=True); return (X*Y).sum(1)/((X**2).sum(1)*(Y**2).sum(1))**.5
def gain(r,K=36,n0=4.,mu0=.5):
    c=np.cumsum(np.c_[np.zeros(len(r)),r],1); m=r.shape[1]; t=np.arange(600,m); b=(n0*mu0+(c[:,t]-c[:,t-K]))/(n0+K/12); w=np.clip(b/mu0,0,2); a=w*r[:,t]; b=r[:,t]; S=lambda z:z.mean(1)/z.std(1)*12**.5; return 10*(S(a)-S(b))
for T in(110,40):
    z0=link(sim(T,0,5)); q=np.quantile(z0,.95); g0=gain(sim(T,0,5)); print(f'{T} years: no health change: link {z0.mean():+.3f}, error {z0.std():.3f}; learner {g0.mean():+.2f} error {g0.std():.2f}')
    for tau in(.25,.4,.6):
        for hl in(3,10): r=sim(T,tau,hl); z=link(r); G=gain(r); print(f'   lasting spread {tau} half-life {hl}: link {z.mean():+.3f}, found {100*(z>q).mean():.0f}%; learner gain {G.mean():+.2f} points at 10% swing, above two errors {100*(G>2*g0.std()).mean():.0f}%')
