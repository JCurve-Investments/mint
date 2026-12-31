"""planted decay: how fast does the pool see that its own profit is gone, against MINT alone (same sequential test, limit set to 10% false alarms in 5 years)"""
import numpy as np
from numpy.random import default_rng
def go(z,ppy,S,N=3000,Y=12,B=42,seed=1):
    z=(z-z.mean())/z.std(); n=len(z); L=int(Y*ppy); m=int(ppy/12); g=default_rng(seed); O={}
    for nm,s in(('well',S),('dead',0.)):
        k=-(-L//B); st=g.integers(0,n,(N,k)); ix=((st[:,:,None]+np.arange(B))%n).reshape(N,-1)[:,:L]; q=(z[ix]+s/ppy**.5)[:,:L//m*m].reshape(N,-1,m).sum(2)/m**.5; mu=S/12**.5; C=np.zeros(N); c=[]
        for t in range(q.shape[1]): C=np.maximum(C-mu*q[:,t]+mu*mu/2,0); c.append(C)
        O[nm]=np.array(c).T
    h=np.quantile(O['well'][:,:60].max(1),.9); hit=O['dead']>h; t=np.where(hit.any(1),hit.argmax(1)+1,999); return round(h,2),'median months',np.median(t),'seen in 3 years',round(100*(t<=36).mean())
import sys; sys.path[:0]=['/home/user/mint/research/institute']; from rules5 import *
calendar(RD); run.DT=len(RD); r=acc5(REAL,dict(mult=1.,late=0,bad=None,ev={},hurt=None),{},{})[0]; on=(RD>='2015-10-01')&(RD<='2025-06-26'); print('MINT alone, planned ratio .85',go((r-REAL.ir)[on],365,.85))
for k in 'bg':
    q=np.load(f'/tmp/pool_{k}_yahoo.npz'); P=q['P']; d=q['d']; 
    for a in('1990','2005'): x=P[d>=np.datetime64(a+'-01-01')]; S=x.mean()/x.std()*252**.5; print('pool',k,'since',a,'ratio',round(S,2),go(x,252,S))
