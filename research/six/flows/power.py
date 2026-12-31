# swings and volume only, no direction looked at
import pandas as pd,numpy as np
b=pd.read_parquet('/tmp/bk/flows/btc.parquet'); g=pd.read_parquet('/tmp/bk/flows/paxg.parquet')
def at(x,days,hh,mm=0): return x.o.reindex((pd.DatetimeIndex(days)+pd.Timedelta(hours=hh,minutes=mm)).tz_localize('America/New_York').tz_convert('UTC').tz_localize(None),method='ffill').values
Y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','m']); D=pd.DatetimeIndex(sorted(Y[Y.m=='SPY'].date.pipe(pd.to_datetime))); D=D[D<'2025-07-01']
for n,x,p in (('btc 15-16 fund era',b,('2023-06-27','2025-06-30')),('btc before',b,('2017-08-18','2023-06-26')),('paxg 12:30-13:30',g,('2020-09-01','2025-06-30'))):
    d=D[(D>=p[0])&(D<=p[1])]; h=(15,16,0) if 'btc' in n else (12.5,13.5,0); r=np.log(at(x,d,h[1])/at(x,d,h[0],1)); s=np.nanstd(r); N=len(d); print(n,N,'days; swing of the hour %.3f%%; error of mean for a sign rule %.4f%% a day = %.1f%% a year; seen at two errors: %.3f%% a day, link %.3f; cost .12%% = %.2f swings'%(100*s,100*s/N**.5,252*100*s/N**.5,200*s/N**.5,2/N**.5,.12/(100*s)))
# volume share of the minutes around 16:00 New York, weekdays v weekends
b['ny']=b.index.tz_localize('UTC').tz_convert('America/New_York'); b['hm']=b.ny.dt.hour*60+b.ny.dt.minute; b['wk']=b.ny.dt.dayofweek<5; b['e']=pd.cut(b.index,pd.to_datetime(['2020-01-01','2023-06-27','2024-01-11','2025-07-01']),labels=['2020-23','to Jan24','funds'])
t=b.groupby(['e','wk','hm']).v.sum().unstack(); t=t.div(t.sum(axis=1),axis=0)*1440
print(pd.DataFrame({'15:00-15:29':t.loc[:,900:929].mean(axis=1),'15:30-15:49':t.loc[:,930:949].mean(axis=1),'15:50-15:58':t.loc[:,950:958].mean(axis=1),'15:59':t[959],'16:00':t[960],'16:01-16:10':t.loc[:,961:970].mean(axis=1),'10:59 (16 Ldn)':t[659],'09:30-09:40':t.loc[:,570:580].mean(axis=1)}).round(2))
