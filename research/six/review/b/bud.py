from y import *
from scipy.stats import norm
w=W(n=8000); w0=w
d=.5*w.db+.5*w.dg; m=.5*w.lb+.5*w.lg; idle=.5*(ib+ig); held=.5*(b.held.reindex(I).ffill().values+g.held.reindex(I).ffill().values)
r=(d[w.ix]+m[:,None]/365).astype(np.float32); T=.04; N=len(r)
def sizes(p,look,cap,floor,years=10):
    S=np.zeros((N,years))
    for y in range(years):
        t=365*y; v=np.full(N,.127) if y==0 else r[:,t-look:t].std(1)*365**.5
        v=np.maximum(1.3*v,floor); z=-norm.ppf(p); dv=.058/1.14; mu=.5*(w.mb+w.mg)
        s=np.zeros(N)
        for k in np.linspace(.02,1.5,75):
            gr=T+k*(mu-(1-idle.mean())*T)-(k*v)**2/2; s=np.where(gr>=z*k*np.hypot(v,dv),k,s)
        S[:,y]=np.minimum(s,cap)
    return S
def run(S):
    q=np.repeat(S,365,1); x=q*r+(q*idle[w.ix]+1-q)*T/365; c=np.cumprod(1+x,1); Y=c[:,364::365]/np.c_[np.ones(N),c[:,364:-1:365]]-1; f=(1-c/np.maximum(np.maximum.accumulate(c,1),1)).max(1); y=Y.ravel()
    return dict(ret=100*np.median(c[:,-1]**.1-1),lose=100*(y<0).mean(),avg=-100*y[y<0].mean(),bad20=-100*np.quantile(y,.05),es=-100*np.sort(y)[:len(y)//20].mean(),fall=100*np.median(f),f20=100*np.quantile(f,.95),size=S.mean())
def m_(S):
    lo,hi=.05,3
    for _ in range(9):
        k=(lo+hi)/2; lo,hi=(k,hi) if run(k*S)['ret']<10.05 else (lo,k)
    return run(k*S)
C=np.full((N,10),.5); p('constant',m_(C))
for lab,a in {'Y1 60d':(.15,60,9,.05),'60d cap .7':(.15,60,.7,.05),'60d cap .6':(.15,60,.6,.05),'365d':(.15,365,9,.05),'365d cap .7':(.15,365,.7,.05),'60d floor swing .165':(.15,60,9,.165)}.items(): p(lab,m_(sizes(*a)))
S=sizes(.15,60,9,.05); H_=np.array([held[w.ix[:,365*y-60:365*y]].mean(1) for y in range(1,10)]).T; nx=np.array([r[:,365*y:365*y+365].std(1) for y in range(1,10)]).T*365**.5
q=S[:,1:].ravel(); h=H_.ravel(); hi=q>=np.quantile(q,.8); print('held last 60 days: biggest fifth of budgets',h[hi].mean().round(2),'others',h[~hi].mean().round(2),' next-year swing',nx.ravel()[hi].mean().round(3),nx.ravel()[~hi].mean().round(3))
