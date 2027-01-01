import hd,numpy as np,pandas as pd
d=pd.read_parquet('/tmp/g7/old/raw.parquet'); a=(np.log(d.h/d.l)*1e4); m=d.index.hour*100+d.index.minute
for y in range(2004,2011):
    for n,(p,q) in dict(winter=('01-05','03-05'),summer=('05-01','09-30'),late=('11-08','12-20')).items():
        k=(d.index>=f'{y}-{p}')&(d.index<=f'{y}-{q}'); 
        if k.sum()<5000: continue
        g=a[k].groupby(m[k]); s=g.sum()/len(set(d.index[k].date)); print(y,n,'bars/day',int(k.sum()/len(set(d.index[k].date))),s.nlargest(4).round(1).to_dict())
h=hd.load('xauusd'); n=h.index.tz_localize('UTC').tz_convert('America/New_York').tz_localize(None); x=pd.Series(np.log(h.c.values),n); x=x[~x.index.duplicated()]; o=np.log(d.c)
for y in ('2009-04','2009-07','2009-11-15','2010-02','2010-06','2011-03-20','2011-12'):
    q=pd.Period(y[:7],'M'); z=o[str(q)]; b={}
    for s in range(-12,13): w=pd.concat([z.rename(index=lambda t:t),x.rename(index=lambda t:t+pd.Timedelta(hours=s))[z.index[0]:z.index[-1]]],axis=1).dropna(); b[s]=(w.iloc[:,0]-w.iloc[:,1]).abs().median()*1e4
    s=min(b,key=b.get); print(y,'broker minus New York hours',s,'typical gap bp',round(b[s],2))
