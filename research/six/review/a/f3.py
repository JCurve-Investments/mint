from f2 import *
e2=tab(exit=120)
print('16:01-18:00 before Jun23',st(e2.g[:'2023-06-26']),'after',st(e2.g[S:]),'| 2024',st(e2.g['2024']),'2025',st(e2.g['2025']))
a=tab().g; b,c=a[:'2023-06-26'],a[S:]; print('after minus before',round(c.mean()-b.mean(),1),'err',round((b.var()/len(b)+c.var()/len(c))**.5,1))
# weekends/placebo
import pandas as pd
A=[d for d in pd.date_range('2023-06-20','2025-06-29')]; w=tab(dd=A)[S:]; w=w[w.index.dayofweek>=5]; print('weekend even',st(w.g[w.even]),'all',st(w.g))
# second price source: Coinbase hourly opens
cb=pd.read_csv('/tmp/ext/coinbase_btcusd_1h.csv',index_col=0,parse_dates=True); print(cb.index[0],cb.index[-1],cb.columns.tolist())
bn=cb.open if 'open' in cb else cb.iloc[:,0]; CB={int(t.timestamp()):v for t,v in zip(cb.index.tz_localize('UTC') if cb.index.tz is None else cb.index,bn)}
O.clear; r=[]
ds=[d for d in days if d>=pd.Timestamp('2023-06-26')]
P={h:np.array([CB.get(ts(d,h*60),np.nan) for d in ds]) for h in(16,17)}
m=np.r_[np.nan,np.log(P[16][1:]/P[16][:-1])]; g=pd.Series(-np.sign(m)*np.log(P[17]/P[16])*1e4,pd.DatetimeIndex(ds)).dropna(); bs=tab(enter=0,sig=0).g; ev=np.array([d.isocalendar()[1]%2==0 for d in g.index]) if len(g) else []
if len(g): print('Coinbase hourly 16-17 even',st(g[ev]),'all',st(g)); 
q=bs[S:]; print('Binance same form',st(q[[d.isocalendar()[1]%2==0 for d in q.index]]),st(q))
h=pd.read_parquet('/tmp/bk/um/h.parquet',columns=['t','c','s']); h['s']=h.s.astype(str)
for lab,ss in(('ETH',['ETHUSDT']),('SOL',['SOLUSDT']),('BTC perp',['BTCUSDT'])):
    z=h[h.s.isin(ss)]; D0=dict(zip(((z.t-pd.Timestamp('1970-01-01'))//pd.Timedelta('1s')+3600).tolist(),z.c)); P={k:np.array([D0.get(ts(d,k*60),np.nan) for d in ds]) for k in(16,17)}
    m=np.r_[np.nan,np.log(P[16][1:]/P[16][:-1])]; g=pd.Series(-np.sign(m)*np.log(P[17]/P[16])*1e4,pd.DatetimeIndex(ds)).dropna()
    if len(g): ev=np.array([d.isocalendar()[1]%2==0 for d in g.index]); print(lab,'even',st(g[ev]),'all',st(g))
