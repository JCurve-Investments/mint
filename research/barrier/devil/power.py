"""Arithmetic of the limits. Nothing here is evidence of profit."""
import sys; sys.dont_write_bytecode=True
import numpy as np,pandas as pd
from math import erf,sqrt
P=lambda x:.5*(1+erf(x/sqrt(2))); K=7.85; R='/home/user/mint/research/'; rng=np.random.default_rng(1)
b=pd.read_csv(R+'bottle2/base_btc.csv',index_col=0,parse_dates=True); g=pd.read_csv(R+'bottle2/base_gold.csv',index_col=0,parse_dates=True)
I=pd.date_range('2015-10-01','2025-06-30'); tb=b.tb.reindex(I).ffill().fillna(0); xb=(b.e1-b.tb).reindex(I).fillna(0); xg=(g.e1-g.tb).reindex(I).fillna(0); xm=.5*xb+.5*xg
sr=lambda x:x.mean()/x.std()*365**.5
print('A. past: ratio btc %.2f gold %.2f mint %.2f | swing mint %.1f%% | daily link of halves %.3f monthly %.3f'%(sr(xb),sr(xg),sr(xm),xm.std()*365**.5*100,xb.corr(xg),xb.resample('ME').sum().corr(xg.resample('ME').sum())))
print('\nB. years needed (80% power, two-sided 5%) = 7.85/reward^2')
for s in(.1,.2,.3,.5,.85,1.3): print('  reward %.2f: %6.0f years'%(s,K/s**2))
S,V=.85,.127
print('\nC. what +d points a year at equal swing needs (MINT ratio .85, swing 12.7%), unlinked overlay')
for d in(.5,1,2):
    s=sqrt((S+d/100/V)**2-S**2); n=S+d/100/V; rho=S/n; te=sqrt(2*(1-rho))*V; print('  +%.1f: own reward %.2f, years judged on the clue %.0f; judged on MINT-against-MINT at equal swing %.0f'%(d,s,K/s**2,K/(d/100/te)**2))
print('\nD. the same clue seen in N independent markets, its own reward per market .26 (=+.5 for MINT): years')
for n in(1,4,8,16,30): print('  N %2d: %.0f'%(n,K/(.26**2*n)))
print('  cross-section, same mechanism, N=8, 15 years of history at hand: smallest visible reward a market %.2f = +%.2f point for MINT'%(sqrt(K/8/15),100*V*(sqrt(S**2+K/8/15)-S)))
print('\nE. twin test: change costs only its tracking gap. d points, gap in swing'); 
for d,t in((.25,.5),(.5,1),(.5,2),(1,3),(2,6)): print('  +%.2f with gap %.1f: %.0f years'%(d,t,K/(d/t)**2))
