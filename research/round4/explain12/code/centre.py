"""How the centre was settled: the level under each reasonable reading, same formula as steps.py, original full-size MINT. T-bill income 1.45 (past) and 2.1 (T-bills at 3%, reviewer)."""
import numpy as np, json
f=lambda b,g,r=1.45:100*np.expm1((r+b*13.2+g*5-14.5**2/200)/100)
def j(m,v0,x,v): w=v0/(v0+v); return m+w*(x-m)
def lv(off,bw,gw): return j(.39,.28**2+.25**2,1.66-off,bw*.38**2),j(.13,.05,.58,gw*.19**2)
R=[]
for n,a in (('both allowances (the published 12)',(.27,2,2)),('choice .27 only',(.27,1,1)),('choice .14 only (measured upper bound)',(.14,1,1)),('half weight only',(0,2,2)),('no allowance beyond joining the coins',(0,1,1))): R.append((n,)+lv(*a))
g=.36
for n,b in (('reviewer: same years only',.52),('reviewer: large coins, first error model',.65),('reviewer: joint model less its own past miss',.75),('reviewer: joint model, final choice',.88),('reviewer: joint model, blind',1.0)): R.append((n,b,g))
print('%-50s %5s %5s %7s %7s'%('reading','btc','gold','old Tb','Tb 3%'))
o=[(n,round(b,2),round(g_,2),round(f(b,g_),1),round(f(b,g_,2.1),1)) for n,b,g_ in R]
for x in o: print('%-50s %5.2f %5.2f %7.1f %7.1f'%x)
a=np.array([x[3:] for x in o]); print('mean',a.mean(0).round(1),'median',np.median(a,0).round(1),'spread between readings',a.std(0,ddof=1).round(1))
m=5.8; z=lambda t:.5*(1-__import__('math').erf((t-14)/m/2**.5)); print('belief 14 (5.8): P above 12, 14.5, 20, 26.6',[round(z(t),2) for t in(12,14.5,20,26.6)],'12 is percentile',round(1-z(12),2)); json.dump(o,open('out/centre.json','w'),indent=1)
