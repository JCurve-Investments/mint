import numpy as np,pandas as pd,json,urllib.request
d=pd.read_parquet('/tmp/g7/old/raw.parquet')[:'2009-03-13']; a=(np.log(d.h/d.l)*1e4); m=d.index.hour*100+d.index.minute
# weeks when Europe and the US differ by 5 hours instead of 6
W=[('2005-03-28','2005-04-01'),('2006-03-27','2006-03-31'),('2007-03-12','2007-03-23'),('2007-10-29','2007-11-02'),('2008-03-10','2008-03-28'),('2008-10-27','2008-10-31')]
for p,q in W:
    k=(d.index>=p)&(d.index<=q+' 23:59'); g=a[k].groupby(m[k]).sum()/5; u=lambda t:round(float(g.reindex(t).sum()),1); print(p,'08:20,08:30,13:29 if NY+6:',u([1420]),u([1430]),u([1929]),'| if NY+5:',u([1320]),u([1330]),u([1829]))
for o in (5,6,7):
    n=(d.index-pd.Timedelta(hours=o)); x=pd.Series(np.log(d.c.values),n); z=x[(n.hour*100+n.minute)<=1559]; z=z.groupby(z.index.normalize()).last()
    if o==5:
        r=urllib.request.Request('https://query1.finance.yahoo.com/v8/finance/chart/GLD?interval=1d&period1=1100822400&period2=1236900000',headers={'User-Agent':'Mozilla/5.0'}); j=json.load(urllib.request.urlopen(r,timeout=30))['chart']['result'][0]; G=pd.Series(np.log(np.array(j['indicators']['quote'][0]['close'],float)),pd.to_datetime(j['timestamp'],unit='s').tz_localize('UTC').tz_convert('America/New_York').tz_localize(None).normalize())
    w=pd.concat([z.reindex(G.index).diff(),G.diff()],axis=1).dropna(); print('hours',o,'link with fund close to close by year',w.groupby(w.index.year).apply(lambda v:v.iloc[:,0].corr(v.iloc[:,1])).round(3).to_dict())
