"""Reverse engineering arithmetic for REPORT.md. Inputs are published figures (source beside each); no market MINT trades is read."""
import numpy as np, pandas as pd
from scipy.stats import norm
from scipy.optimize import brentq
out=[]
def p(k,v,n=''): out.append((k,v if isinstance(v,str) else round(float(v),4),n)); print(f'{k:58s} {out[-1][1]}  {n}')
# 1 Medallion. size and profit in $m, Table 1 of arXiv 2405.10917 (from Zuckerman 2019, Appendix 1)
size=[20,20,30,42,74,122,276,462,637,829,1100,1540,1900,3800,5240,5090]+[5200]*6+[10000]*4+[9500]*3+[10000]*2
prof=[3,0,23,23,35,66,258,244,283,261,628,549,2434,2149,2676,2245,2572,2999,4374,7104,7911,3881,5750,7107,5679,8875,7125,6582,6514,8536,7643]
y=np.arange(1988,2019); g=100*np.array(prof)/np.array(size); assert len(g)==31
perf=np.where(y<=2000,.20,np.where(y==2001,.36,.44)); net=(g-5)*(1-perf); net=np.where(g<5,g-4,net)
# fee path: 5%+20% to 2000, 36% in 2001, 44% from 2002; checked against reported net figures
for yy,r in {1994:70.72,1999:24.48,2000:98.48,2001:33.02,2007:73.7,2008:82.4}.items():
    assert abs(net[y==yy][0]-r)<.6,(yy,net[y==yy],r)
pd.DataFrame(dict(year=y,gross_pct=g.round(1),net_pct_rebuilt=net.round(1))).to_csv('medallion_years.csv',index=False)
cg=lambda a:100*(np.prod(1+np.array(a)/100)**(1/len(a))-1)
p('Medallion gross mean / sd %',f'{g.mean():.1f} / {g.std(ddof=1):.1f}','reported 66.1 / 31.7')
p('Medallion gross / net compound %',f'{cg(g):.1f} / {cg(net):.1f}','reported 63.3 / 37.7')
p('Medallion net mean / sd %',f'{net.mean():.1f} / {net.std(ddof=1):.1f}','reported 39.1-39.2 / 20.3')
p('Medallion years net >=30%',f'{(net>=30).sum()} of 31'); p('  worst net year',net.min())
l3=min(cg(net[i:i+3]) for i in range(29)); p('Medallion worst 3-year net compound %',l3)
p('Medallion ordinary Sharpe from yearly net, 3% cash',(net.mean()-3)/net.std(ddof=1),'understates: spread comes mostly from very good years')
for lab,k,n,m in (('monthly 17 of 148',17,148,12),('quarterly 3 of 49',3,49,4)):
    p(f'Medallion Sharpe implied by losing periods, {lab}',-norm.ppf(k/n)*m**.5,'bell curve, no autocorrelation')
S=-norm.ppf(17/148)*12**.5
for h in (.5075,.51):
    N=(S/(2*h-1))**2; p(f'Medallion independent equal bets/yr needed at hit rate {h}',N,f'{N/252:.0f} a day; {100*N/30e6:.2f}% of 30m trades a year')
b=g[y>=2002].mean(); L=12.5
p('Medallion gross mean 2002-18 %',b); p('  per dollar of positions, 12.5x (%)',b/L)
for d in (1,1.5,2): p(f'  profit per round trip at {d} days held (bp)',1e4*b/100/L/(252/d),'after trading costs, before fees')
p('  unlevered fund before fees, minus same 5%+44%',(b/L-5)*.56,'would be about nil')
p('  book move that makes a 20% loss at 12.5x (%)',20/L)
# 2 Virtu S-1/A
z=-norm.ppf(1/1485); p('Virtu daily mean/sd from 1 loss in 1,485 days',z); p('  yearly Sharpe equivalent',z*252**.5)
a14=343e3/.20; p('Virtu 2014 income a day $',a14,'343k is 20% of total'); p('  per trade $',a14/5.3e6)
p('  independent equal bets/day needed for that ratio at 51%',(z/.02)**2)
# 3 Princeton Newport
t=pd.read_csv('/tmp/ext/funds/tb.csv',index_col=0,parse_dates=True).iloc[:,0]
tb=t['1969-11':'1988-12'].mean(); assert len(t['1969-11':'1988-12'])==230
z=-norm.ppf(3/230); mu=100*(1.151**(1/12)-1); sd=mu/z
p('PNP 3-month T-bill average %',tb,'FRED TB3MS'); p('PNP excess over bills, net %',15.1-tb)
p('PNP implied yearly volatility %',sd*12**.5); p('PNP Sharpe over bills',(15.1-tb)/(sd*12**.5)); p('PNP Sharpe if bills ignored',z*12**.5)
# 4 LTCM: net 43% in 1995, fees 2%+25% , leverage about 28
gr=43/.75+2; p('LTCM 1995 gross of fees %',gr); p('  per dollar of assets at 28x (%)',gr/28); p('  asset fall that takes all capital at 28x (%)',100/28)
# multi-strategy
p('D.E. Shaw Composite net per $ of positions at 4.8x (%)',12.9/4.8,'industry leverage, not firm figure'); p('Return / worst fall D.E. Shaw Composite',12.9/9.81)
# 5 what does 30% with a daily fall below 1% need
rng=np.random.default_rng(1)
def dd(S,yrs,df=None,n=1500):
    k=int(252*yrs); x=rng.standard_normal((n,k),dtype=np.float32) if df is None else (rng.standard_t(df,(n,k))/np.sqrt(df/(df-2))).astype(np.float32)
    m=np.log(1.30)/252; r=m+x*(np.log(1.30)/S/252**.5)
    c=np.cumsum(r,1); c=np.concatenate([np.zeros((n,1),c.dtype),c],1); return 100*(1-np.exp((c-np.maximum.accumulate(c,1)).min(1)))
rows=[]
for yrs in (3,5.5,10):
    for S in (1.6,3,4,6,8,10,12,15):
        a=dd(S,yrs); f=dd(S,yrs,4); rows.append((yrs,S,30/S,np.median(a),(a<1).mean()*100,np.median(f),(f<1).mean()*100))
T=pd.DataFrame(rows,columns=['years','sharpe','vol_pct','median_worst_fall_pct','chance_below_1pct','fat_tail_median','fat_tail_chance']).round(2); T.to_csv('needed_sharpe.csv',index=False); print(T.to_string(index=False))
for s,r in ((.5,.1),(.5,.02),(1,.1),(1,.02)): p(f'Best possible Sharpe, any number of streams of {s}, correlation {r}',s/r**.5)
p('Uncorrelated 0.5-Sharpe streams needed for 10',(10/.5)**2)
p('MINT fall 12% cut to 1%: 14% plan return scaled, over 4% cash',4+(14-4)/12,'assumed cash 4%')
OUT=lambda: pd.DataFrame(out,columns=['item','value','note']).to_csv('reverse.csv',index=False)
# 6 Madoff against the real strategy (Gateway fund, daily prices, Jan 1991 - Oct 2008; December 1990 has a data error)
import json
r=json.load(open('/tmp/ext/funds/yahoo/GATEX.json'))['chart']['result'][0]
s=pd.Series(r['indicators']['adjclose'][0]['adjclose'],pd.to_datetime(r['timestamp'],unit='s')).dropna()['1990-12-31':'2008-10-31']; assert s.index.max()<pd.Timestamp('2025-07-01')
m=s.resample('ME').last().pct_change().dropna()
w=s/s.cummax()-1
p('Gateway fund, real option-hedged stocks: yearly return %',100*((1+m).prod()**(12/len(m))-1),'Jan 1991 to Oct 2008, net'); p('  yearly volatility %',100*m.std()*12**.5); p('  losing months',f'{(m<0).sum()} of {len(m)}'); p('  worst month %',100*m.min()); p('  worst daily fall %',100*w.min())
tb2=t['1990-12':'2008-10'].mean(); p('Madoff feeder Sharpe over bills (reported 10.59% and 2.45%)',(10.59-tb2)/2.45,f'bills {tb2:.2f}%')
OUT()
