import pandas as pd,numpy as np,json
D='/home/user/w/data/r2/intraday/'
c=['sym','t','o','h','l','c','v','ct','qv','n','tb','tq','x']
d=pd.read_csv(D+'d1/all.csv',header=None,names=c,usecols=['sym','t','c','qv','n'])
d=d[pd.to_numeric(d.t,errors='coerce').notna()]
d['t']=pd.to_datetime(d.t.astype('int64'),unit='ms'); d['m']=d.t.dt.strftime('%Y-%m')
print(d.sym.nunique(),d.t.min(),d.t.max())
BAD={'USDCUSDT','BUSDUSDT','TUSDUSDT','FDUSDUSDT','USTCUSDT_X','BTCDOMUSDT','DEFIUSDT','FOOTBALLUSDT','BLUEBIRDUSDT','PAXGUSDT','XAUTUSDT','USD1USDT','XUSDUSDT','XAUUSDT','XAGUSDT'}
for s in d.sym[d.sym.str.contains('SETTLED')].unique():
    a=d[d.sym==s]; b=d[d.sym==s.replace('_','').replace('SETTLED','')]
    print(s,a.t.min().date(),a.t.max().date(),'| plain',b.t.min().date() if len(b) else None,b.t.max().date() if len(b) else None,'overlap days',len(set(a.t[a.qv>0])&set(b.t[b.qv>0])))
d=d[~d.sym.isin(BAD)]
d=d[~d.sym.str.contains('SETTLED')]  # exact duplicates of the plain name
g=d[d.qv>0].groupby(['m','sym']).agg(qv=('qv','sum'),days=('t','nunique')).reset_index()
U={}
ms=sorted(g.m.unique())
for a,b in zip(ms[:-1],ms[1:]):
    x=g[(g.m==a)&(g.days>=20)].sort_values('qv',ascending=False).head(100).reset_index(drop=True)
    have=set(d.sym[(d.m==b)&(d.qv>0)]); miss=[s for s in x.sym if s not in have]
    x=x[x.sym.isin(have)]
    U[b]=[(s,float(q),int(i)+1) for i,(s,q) in zip(x.index,zip(x.sym,x.qv))]
    if b[-2:] in('01','07') or miss: print(b,len(U[b]),'gone before the month:',miss, 'rank100 $m/day',round(x.qv.iloc[-1]/30e6,1))
json.dump(U,open(D+'universe.json','w'))
print(len(U),sum(map(len,U.values())),len({s for v in U.values() for s,_,_ in v}))
