"""Task 5a: monitor when well and when dead. 60-day blocks of E1's days, mean set to the wanted ratio"""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/mint/research/institute'); from rules5 import *
X=dict(mult=1.,late=0,bad=None,ev={},hurt=None); calendar(RD); run.DT=len(RD); r=acc5(REAL,X,{},{})[0]; on=(RD>='2015-10-01')&(RD<='2025-06-26'); x=(r-REAL.ir)[on]; sd=x.std(); z=(x-x.mean())/sd; g=np.random.default_rng(7); n=len(z); N=4000; Yr=10; L=3650; k=-(-L//60)
def mon(S,seed):
    g=np.random.default_rng(seed); st=g.integers(0,n,(N,k)); ix=((st[:,:,None]+np.arange(60))%n).reshape(N,-1)[:,:L]; R=sd*(z[ix]+S/365**.5)+.03/365; W=np.cumsum(np.log1p(R),1); T=np.log1p(.03/365)*np.arange(1,L+1); m=np.arange(29,L,30); W=W[:,m]; hi=np.maximum.accumulate(np.maximum(W,0),1); F=1-np.exp(W-hi); new=np.where(W>=hi-1e-12,np.arange(len(m)),-1); uw=np.arange(len(m))-np.maximum.accumulate(new,1); ex=W-T[m]
    roll2=np.full_like(ex,9.); roll2[:,24:]=ex[:,24:]-ex[:,:-24]; roll3=np.full_like(ex,9.); roll3[:,36:]=ex[:,36:]-ex[:,:-36]
    # sequential test: evidence for 'dead' (0) against 'well' (.85) from monthly results, restarted when under 0
    q=np.diff(np.c_[np.zeros(N),ex],axis=1); s=.13225*(30/365)**.5; mu=.85*.13225*30/365; llr=(-mu*q+mu*mu/2)/s**2; C=np.zeros(N); cu=np.zeros_like(q)
    for t in range(q.shape[1]): C=np.maximum(C+llr[:,t],0); cu[:,t]=C
    return {'look: fall 20 or 24 months':(F>.2)|(uw>=24),'half: fall 25 or 36 months':(F>.25)|(uw>=36),'stop: fall 30':F>.30,'3-year profit under T-bills':roll3<0,'CUSUM 2':cu>2,'CUSUM 3':cu>3,'CUSUM 4':cu>4}
A,D=mon(.85,1),mon(0.,2); H=mon(.4,3); rows=[]
for k_ in A:
    f=lambda B,m: 100*B[k_][:,:m].any(1).mean(); t=np.where(D[k_].any(1),D[k_].argmax(1)+1,999); rows.append((k_,f(A,36),f(A,60),f(A,120),f(D,12),f(D,36),f(D,60),f(D,120),np.median(t),f(H,60)))
P=pd.DataFrame(rows,columns='sign well3y well5y well10y dead1y dead3y dead5y dead10y dead_median_months halfdead5y'.split()).round(0); P.to_csv('out_monitor.csv',index=False); print(P.to_string())
