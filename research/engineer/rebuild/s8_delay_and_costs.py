import sys; sys.path.insert(0,'/home/user/mint/research/engineer/rebuild')
from s4_trace import *
base1=measure(W,simulate(W,1))['ret']
Z=[('(X + D) * .01 / 8760','(X + D) * 0.'),('G * .004 / 8760','G * 0.'),('abs(z) * (.0032 + .02 * gvol[j])','0.'),('c = abs(off) * .0005; D -= c; I[6] -= c; c = abs(off) * (.0003 + .02 * vol[t])','c = 0.; D -= c; I[6] -= c; c = 0.')]
print('all free',measure(W,variant(*Z).simulate(W,1))['ret']-base1)
for z in Z: print(z[0][:30],round(measure(W,variant(z).simulate(W,1))['ret']-base1,3))
print('ledger',{c:round(base1,2) for c in (1,)})
# transit interest and number of moves, candidate 5
S=simulate(W,5);i=W['t'].get_loc(pd.Timestamp('2020-01-01'));p=S['pl'][i:]/S['E'][i:,None];jx=np.abs(np.diff(p[:,2]));jd=np.abs(np.diff(p[:,1]))
m=np.flatnonzero((jd>.035)&(np.diff(p[:,0])!=0));mids=[(x+1)%24==0 for x in m]
print('large dollar moves a year',len(m)/5.486,'mean size',100*jd[m].mean())
# one-hour delay by year, candidate 5
V=variant(("    w, vol, raw = btc_books(P, c in (4, 5, 6), bool(ev))","    w, vol, raw = btc_books(P, c in (4, 5, 6), bool(ev)); w = np.r_[w[:1], w[:-1]]; vol = np.r_[vol[:1], vol[:-1]]"),('if t % 6 == 0 or (redo','if t % 6 == 0 or w[t] != w[t - 1] or (redo'))
a=S['E'][i::24][:2005];b=V.simulate(W,5)['E'][i::24][:2005];d=np.diff(np.log(b))-np.diff(np.log(a));print('1h delay a year %.2f'%(100*d.mean()*365.25))
rng=np.random.default_rng(1);q=[d[np.concatenate([(s+np.arange(91))%2004 for s in rng.integers(0,2004,23)])[:2004]].mean() for _ in range(2000)];print('error',100*np.std(q)*365.25)
y=pd.Series(d,pd.date_range('2020-01-01',periods=2004));print(y.groupby(y.index.year).sum().mul(100).round(2).to_dict(), y.abs().nlargest(3).index.date, (100*y.loc[y.abs().nlargest(6).index]).round(2).to_dict())
a6=simulate(W,6)['E'][i::24][:2005];d=np.diff(np.log(a6))-np.diff(np.log(a));q=[d[np.concatenate([(s+np.arange(91))%2004 for s in rng.integers(0,2004,23)])[:2004]].mean() for _ in range(2000)];print('6 less 5',100*d.mean()*365.25,'error',100*np.std(q)*365.25)
