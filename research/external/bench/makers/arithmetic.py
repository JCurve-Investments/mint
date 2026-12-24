"""EXT-1 makers: arithmetic behind REPORT.md. Normal, independent results assumed throughout."""
import numpy as np
from statistics import NormalDist
from math import sqrt
z=lambda p:-NormalDist().inv_cdf(p)
print('Virtu 2014 dollars per trade',round(435.025e6/252/5.3e6,3))
print('Sharpe implied by 1 losing day in 1485 (normal curve)',round(z(1/1485)*sqrt(252),1))
for n in (16,250,455,2500,25600): print('bets a year',n,'edge/noise per bet for Sharpe 8 =',round(8/sqrt(n),3))
print('MINT edge/noise per trade at Sharpe 1.5, 16 trades',1.5/4)
for r in (.01,.05,.1): print('average link',r,'most that endless extra bets can multiply Sharpe',round(1/sqrt(r),1))
rng=np.random.default_rng(1)
for s in (1.5,3,5,8,10):
    v=.30/s; c=np.cumsum(rng.normal(.30/252,v/sqrt(252),(4000,756)),1)
    c=np.hstack([np.zeros((4000,1)),c]); f=(np.maximum.accumulate(c,1)-c).max(1)
    print('Sharpe',s,'swing',round(v,3),'typical worst 3-year fall',round(np.median(f),4),'share under 1%',round((f<.01).mean(),3))
q=[.8827,.8873,.8048,1.1764,1.2722,1.1713,1.2529,1.2653]
print('QMNIX 2018-20',np.prod(q[:3])-1,'2021-25 a year',np.prod(q[3:])**.2-1,'2018-25 a year',np.prod(q)**.125-1)
print('cat bond index 2023-25 a year',(1.1969*1.1729*1.114)**(1/3)-1)
print('Flow Traders profit/equity 2022',150.2/606,'2023',36.2/((606+586)/2),'2024',159.5/((586+766)/2))
print('Citadel Sec 2025 EBITDA / Q1 capital',6.5/18,'Jane Street July 2026 / end-2025 equity',15/45,'HLP JELLY paper loss',13.5/230)
