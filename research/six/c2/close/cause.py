import numpy as np,pandas as pd
o=np.log(pd.read_parquet('/tmp/d35/minutes.parquet').o[:'2025-06-30 23:59']); D=pd.to_datetime([l.strip() for l in open('/tmp/d35/days.txt')]); D=D[(D>='2023-06-26')&(D<'2025-07-01')]
W=pd.date_range('2023-06-27','2025-06-30'); W=W[W.dayofweek>=5]
def at(d,h,m): return o.reindex((d+pd.Timedelta(hours=h,minutes=m)).tz_localize('America/New_York').tz_convert('UTC').tz_localize(None)).values
def reg(n,d,H,prev=None):
    p=at(d,H,0); p0=np.r_[np.nan,p[:-1]] if prev is None else at(d-pd.Timedelta(days=1),H,0)
    e,s,l,x=at(d,H,1),at(d,H-1,55),at(d,H-1,0),at(d,H+1,0); Z=pd.DataFrame(dict(y=x-e,push=e-s,hour=s-l,rest=l-p0),d).dropna()*1e4
    X=Z[['push','hour','rest']].values; X=np.c_[np.ones(len(X)),X]; b=np.linalg.lstsq(X,Z.y.values,rcond=None)[0]; r=(Z.y.values-X@b)[:,None]*X; A=np.linalg.inv(X.T@X); S=pd.DataFrame(r).groupby(Z.index.to_period('M').astype(str).values).sum().values; se=np.sqrt(np.diag(A@S.T@S@A))
    pay=-np.sign(Z.hour+Z.rest)*Z.y; print(f'{n:22s} n{len(Z)} pay {pay.mean():+.1f} ({pay.std()/len(Z)**.5:.1f}) |',' '.join(f'{k} {b[i+1]:+.3f} ({se[i+1]:.3f}) sd {Z[k].std():.0f}' for i,k in enumerate(('push','hour','rest')))); return Z,pay
Z,p=reg('16:00 trading days',D,16); reg('12:00 trading days',D,12); reg('16:00 weekends',W,16,1)
m=(Z.hour+Z.rest).abs(); q=pd.qcut(m,3,labels=['small day','middle','large day']); print(p.groupby(q,observed=True).agg(['mean',lambda v:v.std()/len(v)**.5]).round(1).to_string())
print(p.groupby(p.index.year*10+(p.index.month>6)+1).agg(['count','mean',lambda v:v.std()/len(v)**.5]).round(1).to_string())
q=pd.qcut(Z.push.abs(),3,labels=['small push','middle','large push']); pp=-np.sign(Z.push)*Z.y; print('against the push',pp.groupby(q,observed=True).agg(['mean',lambda v:v.std()/len(v)**.5]).round(1).to_string())
