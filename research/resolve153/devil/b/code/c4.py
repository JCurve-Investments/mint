"""C4: does a clue with exactly needed_link break even, and how honest is the 90% upper end when markets are linked by date? Seeds 8,500,100 up."""
import sys;sys.path.insert(0,'/home/user/mint/research/resolve153');import numpy as np,pandas as pd,res
from scipy.signal import lfilter
from scipy.stats import norm
s_=.033;c=.001;N=2_000_000
print('--- needed_link: profit after costs as a share of the cost, at exactly the needed link (0 = breaks even)')
for h,phi in ((1,0.),(1,.5),(1,.9),(5,0.),(5,.8),(5,.97),(20,.9),(20,.99)):
    g=np.random.default_rng(8500100+h);z=lfilter([(1-phi**2)**.5],[1,-phi],g.standard_normal(N));e=s_*g.standard_normal(N);rho=phi**h;need=res.needed_link(c,s_,h,rho)
    f=np.convolve(z,np.ones(h))[:N]            # sum of the last h clues, acts on the next day
    sig=np.r_[0,f[:-1]]*s_/h**.5
    def fw(r):q=np.r_[0,np.cumsum(r)];return q[h+1:N+1]-q[1:N-h+1]
    def cor(k):y=fw(e+k*sig);return np.corrcoef(z[:len(y)],y)[0,1]
    lo,hi=0,1
    for _ in range(12):m=(lo+hi)/2;lo,hi=(m,hi) if cor(m)<need else (lo,m)
    r=e+lo*sig;O=[]
    for nm,p in (('held h days',f/h),('registered T1',None)):
        if p is None:q=max(1,h//3);p=pd.Series(z).rolling(q,min_periods=1).mean().where(np.arange(N)%q==0).ffill().values
        w=np.r_[0,p[:-1]];pr=(w*sig*lo).mean();co=np.abs(np.diff(w)).mean()*c;O.append(f'{nm} {pr/co-1:+.2f}')
    print(f'h {h} memory over h {rho:.2f} needed {need:.4f}: ',O)
print('--- rank link against plain link at .03: ',round(6/np.pi*np.arcsin(.03/2),4))
print('--- coverage of the 90% upper end: share of made-up histories with the true link above it (should be 5%)')
def blocklink(X,Y,days,blk,B=0):
    v=(X*Y);b=days//blk;K=b.max()+1;S=np.zeros(K);np.add.at(S,b,v.sum(1));n=np.bincount(b,minlength=K)*X.shape[1];m=S.sum()/n.sum();e=((S-m*n)**2).sum()**.5/n.sum();return m,e
for nm,M,T,cm,ch,phi,h in (('one market, 10 years, fast clue',1,2500,0,0,0.,1),('one market, slow clue, 5 days',1,2500,0,0,.97,5),('5 markets half linked, same clue',5,5000,.5,1.,.9,1),('40 coins 5 years, linked .6, own clues linked .5',40,1800,.6,.5,.9,1),('200 shares linked .3, clues linked .3, 5 days',200,2500,.3,.3,.9,5),('40 coins 3.5 years, same clue, 5 days',40,1280,.6,1.,.97,5)):
    miss=[];se=[];sd=[]
    for s in range(300):
        g=np.random.default_rng(8500200+s);ar=lambda k:lfilter([(1-phi**2)**.5],[1,-phi],g.standard_normal((T+300,k)),axis=0)[300:]
        z=ch**.5*ar(1)+(1-ch)**.5*(ar(M) if ch<1 else 0);vol=np.exp(.4*lfilter([(1-.98**2)**.5],[1,-.98],g.standard_normal((T,1)),axis=0));R=vol*(cm**.5*g.standard_normal((T,1))+(1-cm)**.5*g.standard_normal((T,M)));L=.02
        f=np.vstack([np.zeros((1,M)),np.array(np.apply_along_axis(lambda a:np.convolve(a,np.ones(h))[:T],0,np.broadcast_to(z,(T,M))))[:-1]]);R=R+L*f/h**.5*(1/max(1.,1+2*sum((1-j/h)*phi**j for j in range(1,h))))
        q=np.vstack([np.zeros((1,M)),np.cumsum(R,0)]);y=(q[h+1:]-q[1:-h]) if h>0 else 0;x=np.broadcast_to(z,(T,M))[:len(y)];rk=lambda a:(lambda r:(r-r.mean(0))/r.std(0))(a.argsort(0).argsort(0).astype(float));m,e=blocklink(rk(x),rk(y),np.arange(len(y)),91 if h>1 or M>1 else 91);sd.append(m);se.append(e)
    sd=np.array(sd);se=np.array(se);tr=sd.mean();print(f'{nm}: true about {tr:.3f}, real spread {sd.std():.4f}, stated error {se.mean():.4f}, upper end too low in {100*(sd+1.645*se<tr).mean():.0f}% of histories')
