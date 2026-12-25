"""Own simulation of the best $10,000 cell of smallbook (20 trend / 10 coin pot / 20 event cash / 50 bills), from the words of its plan. Not its code."""
import numpy as np, pandas as pd
d=pd.read_csv('smallbook/out/series.csv',index_col=0,parse_dates=True); d=d[(d.index>='2020')&(d.index<'2025-07')]
mk=[g for _,g in d.groupby([d.index.year,d.index.month])]; late=[g for g in mk if g.index[0]>=pd.Timestamp('2024-07-01')]
from numba import njit
@njit
def path(x,ev):
    V=10000.;pk=V;mf=0.
    for i in range(len(x)):
        V=V*(1+x[i])+ev[i]; pk=max(pk,V); mf=max(mf,1-V/pk)
    return V,mf
r=np.random.default_rng(7); N=1500; EV=11756.
tm=d.trend_fund.mean()*365.25; exc=d.crash_c.mean()*365.25; thin=d['thin_USDC_shut_10000'].dropna().mean()*365.25
def run(thin_on=True,E_fix=None,crowd=1.,fail=True,w=(.2,.1,.2)):
    R=[];F=[]
    for _ in range(N):
        mu=r.triangular(.04,.14,.24); E=E_fix if E_fix is not None else r.triangular(0,1000,5000); C=r.triangular(0,.5,1)/100*.79; Th=r.triangular(0,1,2); E*=.8*crowd
        s=E/EV; x=[];ev=[]
        for _ in range(66):
            g=mk[r.integers(66)]; n=len(g); l=late[r.integers(12)]; n2=min(n,len(l))
            a=w[0]*(g.trend_fund.values-d.trend_fund.mean()+mu/365.25)+(1-w[0]-w[1]-w[2])*g.bills.values
            a=a+g.crash_c.values*(C/exc)
            if thin_on: t=np.zeros(n); t[:n2]=np.nan_to_num(l['thin_USDC_shut_10000'].values[:n2]); e_t=t*.5*Th
            e=np.zeros(n); q=np.nan_to_num(l.ev_5000.values[:n2]); m=EV/365.25; e[:n2]=m*s+(q-m)*np.sqrt(max(s,0)); e[n2:]=m*s; x.append(a); ev.append(e+(e_t if thin_on else 0))
        x=np.concatenate(x); ev=np.concatenate(ev); T=len(x)
        for t in np.nonzero(r.random(T)<1/730.5)[0]: ev[t:t+5]-=100; ev+=500/T
        ex=np.zeros(T)
        if fail:
            k=r.geometric(1-.97**(1/365.25)); 
            if k<T: ex[k]=-w[1]
            k=r.geometric(1-.99**(1/365.25))
            if k<T: ex[k]-=2000/10000*.6; ev[k:]=0
        V,mf=path(x+ex,ev)
        R.append((V/10000)**(365.25/T)-1); F.append(mf)
    R=100*np.array(R);F=100*np.array(F); g=lambda a,b: round(100*((R>=a)&(F<=b)).mean(),1)
    return dict(ret=round(np.median(R),1),fall=round(np.median(F),1),lo_hi=np.percentile(R,[5,95]).round(1).tolist(),g20_5=g(20,5),g30_5=g(30,5),g25_5=g(25,5))
print('raw a year: trend',tm,'crash C',exc,'thin',thin)
print('base',run()); print('no thin',run(thin_on=False)); print('crowded .39',run(crowd=.39)); print('E=3000',run(E_fix=3000)); print('E=5000',run(E_fix=5000))
