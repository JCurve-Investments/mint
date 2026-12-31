"""Is it the number of bets? chance at a planned 10% (T 4) from growth/swing arithmetic, years of swing 16.5 for daily 12.7"""
import numpy as np
from scipy.stats import norm
def chance(S,R=.10,T=.04,doubt=0.):   # S = yearly reward for risk of whole; size solved
    s=S-np.sqrt(max(S*S-2*(np.log1p(R)-np.log1p(T)),0)); return 100*norm.cdf(-np.log1p(R)/np.hypot(s,doubt*s)),100*s
S0=(.5*(.202+.051)+(.0-0))  # excess of idle interest handled below
from y import *
mu=.5*(.202+.051)-.04*(1-.5*(ib.mean()+ig.mean())); S=mu/.165; print('fused yearly reward over T-bills (year swing)',round(S,2),'on daily swing',round(mu/.127,2))
for k in(1,2,4,8): print('bets x',k,'same reward each',[round(v,1) for v in chance(S*k**.5,doubt=.31)],' | total reward unchanged (each bet weaker)',[round(v,1) for v in chance(S,doubt=.31)])
print('one bet, reward x1.41 / x2',[round(chance(S*q,doubt=.31)[0],1) for q in(1.41,2)])
c=np.corrcoef(pd.Series(xb).groupby(np.arange(L)//7).sum(),pd.Series(xg).groupby(np.arange(L)//7).sum())[0,1]; sb,sg=.24,.085; f=(sb+sg)**2/(sb**2+sg**2+2*c*sb*sg); print('effective bets in fused',round(f,2),'in SPLIT',round((.23*sb+.41*sg)**2/((.23*sb)**2+(.41*sg)**2),2),'Bitcoin share of variance fused',round(sb**2/(sb**2+sg**2),2),'split',round((.23*sb)**2/((.23*sb)**2+(.41*sg)**2),2))
