import sys,json,urllib.request,numpy as np,pandas as pd
d=pd.read_parquet('/tmp/g7/h/xauusd.parquet'); d.ts=pd.to_datetime(d.ts).dt.tz_localize(None); d=d[(d.ts<'2025-07-01')&(d.open>0)].drop_duplicates('ts').set_index('ts').sort_index()
# REPAIR found by the data check: the export added 5 hours all year to New York clock time, so summer stamps are an hour late
_n=(d.index-pd.Timedelta(hours=5)); d.index=_n.tz_localize('America/New_York',ambiguous=True,nonexistent='shift_forward').tz_convert('UTC').tz_localize(None); d=d[~d.index.duplicated()].sort_index()
print('rows',len(d),d.index[0],d.index[-1])
ny=d.index.tz_localize('UTC').tz_convert('America/New_York'); o=np.log(d.open)
a=(np.log(d.close)-o).abs(); hm=ny.hour*100+ny.minute; dst=np.array([x!=pd.Timedelta(0) for x in [0]]) if 0 else (ny.tz_localize(None)-d.index.values).total_seconds()==-4*3600
for n,m in(('summer',dst),('winter',~dst)): print(n,'largest minutes NY',(a[m].groupby(hm[m]).mean()*1e4).nlargest(4).round(1).to_dict())
mo=ny.month; da=ny.day
for n,m in(('weeks when only the US has summer time',((mo==3)&(da>14)&(da<25))),('first week of November after the US change',(mo==11)&(da>7)&(da<14))): print(n,(a[m].groupby(hm[m]).mean()*1e4).nlargest(3).round(1).to_dict())
q=urllib.request.Request('https://query1.finance.yahoo.com/v8/finance/chart/GLD?interval=1d&period1=1230768000&period2=1751241600',headers={'User-Agent':'Mozilla/5.0'}); k=json.load(urllib.request.urlopen(q,timeout=40))['chart']['result'][0]
D=pd.DatetimeIndex([pd.Timestamp(s,unit='s',tz='UTC').tz_convert('America/New_York').date() for s in k['timestamp']]); g=pd.Series(k['indicators']['quote'][0]['close'],D); D=D[(D>=d.index[0])&(D<=d.index[-1])]
I=d.index.values
def at(h,m,tz='America/New_York'):
    t=(D+pd.Timedelta(hours=h,minutes=m)).tz_localize(tz).tz_convert('UTC').tz_localize(None).values.astype(I.dtype); i=np.searchsorted(I,t); ok=i<len(I); i=np.minimum(i,len(I)-1); ok&=(I[i]-t)<=np.timedelta64(5,'m'); return pd.Series(np.where(ok,o.values[i],np.nan),D)
c=at(15,59); print('link with fund by year',{y:round(x,2) for y,x in pd.concat([c.diff(),np.log(g[D]).diff()],axis=1).groupby(D.year).apply(lambda z:z.iloc[:,0].corr(z.iloc[:,1])).items()})
if 'score' not in sys.argv: sys.exit()
def rep(n,r):
    r=(r*1e4).dropna(); L=[]
    for z in(r,r[:'2016'],r['2017':]):
        e=max(z.std()/len(z)**.5,(((z-z.mean()).groupby(z.index.to_period('M')).sum()**2).sum())**.5/len(z)); L.append(f'{z.mean():+.2f} ({e:.2f}) n{len(z)}')
    print(f'{n:28s}',' | '.join(L))
def forms(n,h,m,tz='America/New_York'):
    f=lambda k:at((h*60+m+k)//60,(h*60+m+k)%60,tz); p=f(0).shift()
    rep(n+' M with',np.sign(f(-60)-p)*(f(0)-f(-59))); rep(n+' R against',-np.sign(f(-5)-p)*(f(60)-f(1)))
print('bp before costs: all | 2009-16 | 2017-24'); forms('MAIN 13:30 NY',13,30); forms('16:00 NY',16,0); forms('10:30 London',10,30,'Europe/London'); forms('15:00 London',15,0,'Europe/London')
