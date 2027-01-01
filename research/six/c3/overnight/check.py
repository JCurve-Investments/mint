# second computation of Tokyo by another path: local-time series, last close at or before the clock, no shared helper but the loader
import fixed,pandas as pd,numpy as np
x=fixed.load('jpxjpy').c; x.index=x.index+pd.Timedelta('1min')
def asof(day,h,m,tz):
    t=(day+pd.Timedelta(hours=h,minutes=m)).tz_localize(tz).tz_convert('UTC').tz_localize(None); i=x.index.searchsorted(t,side='right')-1; return x.iloc[i] if i>=0 and t-x.index[i]<=pd.Timedelta('6min') else np.nan
R=[]
for d in pd.bdate_range('2010-11-15','2025-03-20'):
    h=(15,30) if d>=pd.Timestamp('2024-11-05') else (15,0); R.append((d,asof(d,h[0]-1,h[1],'Asia/Tokyo'),asof(d,*h,'Asia/Tokyo'),asof(d,h[0],h[1]+5,'Asia/Tokyo'),asof(d,8,0,'Europe/London')))
T=pd.DataFrame(R,columns=['d','a','c','e','x']).set_index('d').dropna(); s=1e4*np.log(T.c/T.a); r=1e4*np.log(T.x/T.e); w=(-s/(s**2).rolling(60,min_periods=40).mean().shift(1)**.5).clip(0,2); k=w>0
def out(k,n): m=(r*w)[k].sum()/w[k].sum(); q=((r-m)*w)[k]; q=q.groupby(q.index.to_period('M')).sum(); print(n,'%+.2f (%.2f) n %d'%(m,(q**2).sum()**.5/w[k].sum(),k.sum()))
out(k,'Tokyo all'); 
for a,b in((2010,2016),(2017,2020),(2021,2025)): out(k&(T.index.year>=a)&(T.index.year<=b),(a,b))
