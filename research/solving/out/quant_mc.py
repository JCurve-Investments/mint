"""Generic random-return arithmetic. NO market data. Units: years, 252 days. rf = T-bill return (assumed 3%)."""
import numpy as np, sys
from scipy.stats import norm
from scipy.optimize import brentq
RF=.03; D=252; Y=10; N=1500; T=D*Y
rng=np.random.default_rng(20261228)
def std(x): return (x-x.mean())/x.std()
def shape(k,n=N):
    z=rng.standard_normal((n,T)).astype('f4')
    if k=='normal': return z
    if k=='fat+clustered':      # stochastic vol, half-life 1 month, plus student-t days
        a=np.exp(-np.log(2)/21); h=np.zeros((n,T),'f4'); e=rng.standard_normal((n,T)).astype('f4')
        h[:,0]=e[:,0]
        for t in range(1,T): h[:,t]=a*h[:,t-1]+np.sqrt(1-a*a)*e[:,t]
        return std(z*np.exp(.5*h)/np.sqrt(rng.chisquare(5,(n,T))/5).astype('f4'))
    if k=='rare big losses' or k=='rare big wins':  # ~1 jump/yr carrying half the variance
        j=(rng.random((n,T))<1/D).astype('f4'); x=np.sqrt(.5)*z+(j-1/D)*np.sqrt(.5/(1/D*(1-1/D)))*(-1 if 'loss' in k else 1)
        return x
    if k.startswith('ar'):      # serial dependence of the income itself, same daily swing
        p=float(k[2:]); x=z.copy()
        for t in range(1,T): x[:,t]=p*x[:,t-1]+np.sqrt(1-p*p)*z[:,t]
        return x
def run(x,S,vol,rf=RF):
    r=np.maximum((rf+S*vol)/D+vol/np.sqrt(D)*x,-.99)
    w=np.cumsum(np.log1p(r),axis=1)
    pk=np.maximum(np.maximum.accumulate(w,1),0)
    dd=1-np.exp((w-pk).min(1)); yr=np.diff(np.c_[np.zeros(len(w)),w[:,D-1::D]],axis=1)
    return np.exp(np.median(w[:,-1])/Y)-1, np.median(dd), np.quantile(dd,.95), (yr<0).mean(), (yr>=0).all(1).mean()
def vol_for_dd(x,S,dd,q=1): return brentq(lambda v: run(x,S,v)[q]-dd,1e-4,1.2,xtol=3e-4)
def ret_at(x,S,dd): v=vol_for_dd(x,S,dd); return run(x,S,v)[0],v
def need(x,g,dd): return brentq(lambda S: ret_at(x,S,dd)[0]-g,.05,14,xtol=.02)
def mdd_formula(S,vol,rf=RF):   # Magdon-Ismail & Atiya, large T; drift = log growth
    m=rf+S*vol-vol**2/2; return 1-np.exp(-(vol**2/m)*(.5*np.log(m*m*Y/(2*vol**2))+.98176))
X=shape('normal')
print('1) formula v simulation: S vol | sim growth, median fall, 1in20 fall | formula mean fall')
for S,v in [(.8,.15),(.8,.10),(1.5,.10),(2,.12),(3,.10),(8,.034)]:
    r=run(X,S,v); print(S,v,*np.round(np.array(r[:3])*100,1),'|',round(mdd_formula(S,v)*100,1), 'log-growth formula',round(100*(np.exp(RF+S*v-v*v/2)-1),1))
print('2) Sharpe needed'); 
for g in (.10,.15,.20,.25,.30): print(g,[round(need(X,g,d),2) for d in (.01,.05,.07,.10,.15,.20)])
print('3) return at typical fall 5/7/10/15/20 by Sharpe')
for S in (.5,.8,1,1.25,1.5,2,2.5,3): print(S,[tuple(np.round(np.array(ret_at(X,S,d))*100,1)) for d in (.05,.07,.10,.15,.20)])
print('4) add ONE stream to .8: optimal joint Sharpe, risk share, gain at falls 5/10/19')
b={d:ret_at(X,.8,d)[0] for d in (.05,.10,.19)}
for r in (0,.3):
  for s in (.3,.5,1.):
    C=np.array([[1,r],[r,1]]); mu=np.array([.8,s]); w=np.linalg.solve(C,mu); J=np.sqrt(mu@w); w=w/abs(w).sum()
    print('rho',r,'s',s,'joint',round(J,3),'risk share new',round(w[1],2),{d:round(100*(ret_at(X,J,d)[0]-b[d]),2) for d in b})
print('base',{d:round(100*b[d],2) for d in b})
print('5) N equal streams of s, corr rho -> joint; and N needed')
for s in (.3,.5,.7,1.):
  for r in (0,.1,.2,.3):
    n=lambda J:(lambda k: np.inf if k<=0 else (1-r)/k)(s*s/J**2-r)
    print(s,r,'N=5:%.2f N=10:%.2f cap:%s'%(s*np.sqrt(5/(1+4*r)),s*np.sqrt(10/(1+9*r)),'inf' if r==0 else round(s/np.sqrt(r),2)),'need 1.5/2.1/3.2/8:',[round(n(J),1) for J in (1.5,2.1,3.2,8.)])
print('6) MINT .8 plus N new streams: joint')
for s in (.3,.4,.5,.7):
  for r in (0,.1,.2):
    o=[]
    for n in (1,2,3,4,5,6,8,10):
      C=np.full((n+1,)*2,r); np.fill_diagonal(C,1); m=np.r_[.8,[s]*n]; o.append(round(float(np.sqrt(m@np.linalg.solve(C,m))),2))
    print(s,r,o)
print('7) losing year and ten straight winners: vol 10%'); 
for S in (.5,.8,1,1.5,2,2.5,3,4): r=run(X,S,.10); print(S,'P(lose yr) %.1f%%'%(100*r[3]),'10 of 10 %.0f%%'%(100*r[4]),'approx %.1f%%'%(100*norm.cdf(-(RF+S*.1-.005)/.1)))
print('8) shape at SAME Sharpe .8 vol 15%: growth, median fall, 1in20, P lose; Sharpe for 15%/7% and 30%/10%')
for k in ('normal','fat+clustered','rare big losses','rare big wins','ar-0.1','ar0.1'):
    x=X if k=='normal' else shape(k); r=run(x,.8,.15); print(k,*np.round(np.array(r)*100,1),[round(need(x,.15,.07),2),round(need(x,.30,.10),2)])
print('9) correlation that jumps: 6 streams each .5, uncorrelated in calm; common shock days')
n=1500
for share in (0,.1,.25):   # share of each stream's variance that comes from a common one-sided shock ~1/yr
    j=(rng.random((n,T))<1/D).astype('f4'); c=-(j-1/D)/np.sqrt(1/D*(1-1/D))
    m=sum(np.sqrt(1-share)*rng.standard_normal((n,T)).astype('f4') for _ in range(6))/6+np.sqrt(share)*c
    sd=m.std(); J=.5/sd; x=m/sd; print('shock share',share,'avg corr',share,'joint Sharpe',round(J,2),'return at 10% typical fall',round(100*ret_at(x,J,.10)[0],1),'1in20 fall',round(100*run(x,J,ret_at(x,J,.10)[1])[2],1))
print('10) insurance: hedge costs c%/yr, removes part of beta loss. break-even: S after = (S*vol-c)/vol2')
for c in (.01,.02): print(c,'vol must fall from 15% to',round((.8*.15-c)/.8*100,1),'% just to keep Sharpe .8')
print('11) years to prove one stream (80% power, one-sided 5%)',{s:round(6.18/s**2,1) for s in (.3,.5,.7,1,1.5,2)})
