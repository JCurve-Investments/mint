from act import *
x=duk('XAUUSD'); print('negative or zero spread quotes',int(x.neg.sum()),'of',int(x.n.sum())); d=pd.Series(x.index.tz_convert('America/New_York'))
def dst(z): h=pd.Series(x.index.normalize().unique()); return pd.Series([(t+pd.Timedelta(hours=12)).tz_convert(z).utcoffset().total_seconds()/3600 for t in h],index=h).reindex(x.index.normalize()).values
a=dst('America/New_York')+5; b=dst('Europe/London'); S=np.where((a==1)&(b==1),'summer',np.where((a==0)&(b==0),'winter','mixed')); r=np.log(x.h/x.l).values*1e4
for s in('summer','winter','mixed'):
  for p in((2016,2018),(2019,2021),(2022,2025)):
    k=(S==s)&(d.dt.year>=p[0]).values&(d.dt.year<=p[1]).values&(d.dt.hour.isin([7,8,9])).values; m=(d.dt.hour*60+d.dt.minute)[k]; g=pd.Series(r[k]).groupby(m.values).mean(); n=x.n[k].groupby(m.values).mean(); i,j=g.idxmax(),n.idxmax(); print(s,p,'largest range',f'{i//60}:{i%60:02d}',round(g[i]/g.median(),1),'most quotes',f'{j//60}:{j%60:02d}')
  
o=old(); o=o[o.index>='2016']; A=np.log(x.c).resample('5min').last().ffill().diff(); B=np.log(o.c).resample('5min').last().ffill().diff()
for k in(-60,0,60): print('price match with old file, shift',k,round(A.corr(B.shift(freq=f'{k}min')),3))
h=pd.concat([x.n.resample('h').sum(),o.n.resample('h').sum()],axis=1).dropna(); h=h[(h>0).all(axis=1)]; print('hourly counts link of the two sources (log change)',round(np.log(h).diff().corr().iloc[0,1],3))
print(x.n.groupby(x.index.year).median().to_dict()); print((x.groupby(x.index.year).size()).to_dict())
