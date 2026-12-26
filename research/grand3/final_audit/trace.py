"""Own recomputation of drawn (and some extra) headline numbers from saved series."""
import json, numpy as np, pandas as pd
from math import erf, sqrt
P=lambda z: .5*(1-erf(z/sqrt(2)))
J=lambda f: json.load(open(f))
def yr(x,nw=0):  # % a year on calendar days, simple error, month error
    x=x.dropna(); m=x.mean()*365.25; s=x.std()/np.sqrt(len(x))*365.25
    g=x.groupby([x.index.year,x.index.month]).agg(['sum','count']); r=g['sum']-x.mean()*g['count']
    sm=np.sqrt((r**2).sum()*len(r)/(len(r)-1))/len(x)*365.25
    return round(m,2),round(s,2),round(sm,2)
c=pd.read_csv('crash/out/daily_cd.csv',index_col=0,parse_dates=True); 
k=100 if c.abs().max().max()<.2 else 1
pool={f:(c['c_'+f]+c['d_'+f])/2*k for f in('base','A','B','C')}
print('span',c.index[0],c.index[-1])
for f in pool: print('crash',f,yr(pool[f]),'less base',yr(pool[f]-pool['base']))
for f in('base','C'): 
    x=(c['c_'+f]*k); print(' c only since 2022',f,yr(x[x.index>='2022']))
d=pd.read_csv('portfolio/out/daily.csv',index_col=0,parse_dates=True)
def rf(x): 
    e=(1+x).cumprod(); y=(x.index[-1]-x.index[0]).days+1
    return round((e.iloc[-1]**(365.25/y)-1)*100,1), round((1-e/e.cummax().clip(lower=1)).max()*100,1)
for n in ['MINT','MINT + 200-day','60% MINT + T-bills','CORE','GROWTH','D5 (SPREAD)','CORE as reviewed in Round II','GROWTH as reviewed in Round II']:
    x=d[n].dropna(); x=x[(x.index>='2020')&(x.index<'2025-07')]; e=(1+x).cumprod(); r12=(e/e.shift(365)-1).dropna(); m=e.resample('ME').last(); mm=(m/m.shift(12)-1).dropna()
    print(n,rf(x),'12m>0,>30%',round((r12>0).mean()*100),round((r12>.3).mean()*100),'monthly',round((mm>0).mean()*100),round((mm>.3).mean()*100))
x=d[(d.index>='2020')]; w=.62*x['MINT + 200-day']+.38*x['T-bills']; print('62%',rf(w))
mt=x.groupby([x.index.year,x.index.month]).apply(lambda g:(1+g).prod()-1); L=mt['MINT']<0
print('losing months',L.sum(),len(L),mt.loc[L,'MINT'].mean()*100,'crash cautious',mt.loc[L,'crash orders cautious'].mean()*100)
b=pd.read_csv('smallbook/out/crash_dollar_BUSD_daily.csv',index_col=0,parse_dates=True)
for q in ['quote_C_10000','usdt_C_10000','quote_base_10000','usdt_base_10000']: print(q,len(b),yr(b[q]))
f=pd.read_parquet('thinpairs/out/fills_confirm.parquet')
def cl(z):
    m=z.net.mean(); r=(z.net-m).groupby(z.day).sum(); mo=(z.net-m).groupby(z.m).sum()
    return round(m,2),round(np.sqrt((r**2).sum())/len(z),2),round(np.sqrt((mo**2).sum())/len(z),2),len(z),z.day.nunique()
print('H1',cl(f),'2025',cl(f[f.m>='2025']))
u=pd.read_csv('principle/out/p5_confirm_fills_cap.csv'); print(u.columns.tolist(),len(u))
