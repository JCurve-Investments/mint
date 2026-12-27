"""Joins the evidence of s8_middle.py into a yearly return for Original Best MINT at full size."""
import json,numpy as np,pandas as pd
from math import erf
OUT='/home/user/mint/research/round4/plan/out/'; rng=np.random.default_rng(0)
VB,VG,REST,V=13.2,5.0,1.45,14.5                    # yearly swing of the two halves on the account, income without any trend, whole swing (middle of the two windows)
ret=lambda b,g:100*np.expm1((REST+b*VB+g*VG-V*V/200)/100)
def join(m0,v0,x,v): w=v0/(v0+v); return m0+w*(x-m0),(v0*v/(v0+v))**.5,w
rec,rse,sdtry=1.66,.38,.12; emax=lambda n:np.sort(rng.standard_normal((4000,n)),1)[:,-1].mean(); defl={n:sdtry*emax(n) for n in(10,50,600)}; print('taken off for choice among tries',{k:round(v,2) for k,v in defl.items()})
# fading: yearly Sharpe as noisy looks at a level that wanders by q a year
y=dict(zip(range(2015,2026),[4.75,2.51,2.75,-1.93,1.73,2.76,1.47,-2.0,2.35,1.02,-.09])); le={2015:.25,2025:.5}
def wander(q,m=1.,v=4.):
    for t in y: v+=q*q*le.get(t,1); s=1.05**2/le.get(t,1); k=v/(v+s); m+=k*(y[t]-m); v*=1-k
    return m,v**.5
for q in(0,.2,.4,.6): print('level that wanders',q,'a year: last level %.2f (%.2f)'%wander(q))
w4=wander(.4); GP=join(.13,.10**2+.2**2,.58,.19**2*2); GF=join(.13,.10**2+.2**2,.58,.19**2); print('gold half',GP,GF)
R=[]
def add(n,b,sb,g=GP): z=ret(b+sb*rng.standard_normal(200000),g[0]+g[1]*rng.standard_normal(200000)); R.append(dict(case=n,btc=b,btc_se=sb,gold=g[0],ret=ret(b,g[0]),sd=z.std(),lo=np.quantile(z,.05),hi=np.quantile(z,.95)))
C,ce=.39,.28; d=defl[50]
add('record at its word',rec,rse,(.58,.19,1)); add('record less choice among 50 tries',rec-d,rse,GF)
for t in(.15,.25,.5,1.): b=join(C,ce**2+t*t,rec-d,2*rse**2); add(f'coins + half record, Bitcoin may differ from coins by {t}'+(' (MAIN)' if t==.25 else ''),b[0],b[1])
for n in(10,600): b=join(C,ce**2+.25**2,rec-defl[n],2*rse**2); add(f'main, {n} tries',b[0],b[1])
b=join(C,ce**2+.25**2,rec-d,rse**2); add('coins + full record',b[0],b[1],GF); b=join(C,ce**2+.25**2,w4[0]-d,w4[1]**2); add('coins + fading record',b[0],b[1])
add('coins only',C,(ce**2+.25**2)**.5,(.13,.2,0)); add('coins at half (crowding goes on)',C/2,.3,(.13,.2,0)); add('no trend skill',0,0.001,(0,.001,0))
R=pd.DataFrame(R).round(2); print(R.to_string()); R.to_csv(OUT+'middle_estimate.csv',index=False)
