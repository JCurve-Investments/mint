import pandas as pd,numpy as np
exec(open('m3b.py').read().split("E=dict")[0]); print('--- M3')
x=pd.read_csv('m3_monthly.csv',index_col=0); x.index=pd.PeriodIndex(x.index,freq='M')
for a,z in(('2020','2025'),('2021','2024'),('2022','2025')): q=x[a:z].ex; print(a,z,'implied less bill %.2f (%.2f), net of .15 %.2f, median %.2f'%(q.mean(),q.std()/len(q)**.5,q.mean()-.15,q.median()),len(q))
b=100*np.log(A['GC=F']/S).dropna()['2020':]; b=b[b.index.day<=26]; T=(27-b.index.day)/365; ex=b-100*R.DTB3.reindex(b.index,method='ffill').values*T; on=None; o=[]
# a contract later than the front shows as a whole month's carry too much: take the month's own lowest whole-month multiple off
mth=ex.groupby(ex.index.to_period('M')); rate=100*R.DTB3.reindex(b.index,method='ffill')/12; lag=(mth.transform('median')/rate).round().clip(0,4).where(rate>.5,0); ex2=ex-lag*rate
n=ex2.shift(-1)
for t in ex2.index:
    if on is None and ex2[t]>.5: on=t
    elif on is not None and (ex2[t]<.1 or t.month!=on.month): o.append((on,t,ex2[on],ex2[on]-(ex2[t] if t.month==on.month else 0)-.04)); on=None
e=pd.DataFrame(o,columns='in out gap gain'.split()); print('stress days by year',(ex2>.5).groupby(ex2.index.year).sum().to_dict()); print(e.round(2).to_string())
print('--- M5'); from m5 import ev
C='ADA BCH BNB DOT LINK LTC XRP SOL'.split()
for nm,k,c in(('BTC ETH','um',['BTC','ETH']),('eight','cm',C)):
    q=ev(k,c,thr=.006).dropna(subset=['gain']); g=q.groupby('t').gain.mean()*100; print(nm,len(q),'weekends',len(g),'gross %+.3f (%.3f) net %+.3f'%(g.mean(),g.std()/len(g)**.5,g.mean()-.2),(q.gain*100).groupby(q.t.dt.year).agg(['mean','size']).round(2).to_dict())
    q=ev(k,c,1,2,.006).dropna(subset=['gain']); g=q.groupby('t').gain.mean()*100; print('   midweek control',len(q),'%+.3f (%.3f)'%(g.mean(),g.std()/len(g)**.5))
