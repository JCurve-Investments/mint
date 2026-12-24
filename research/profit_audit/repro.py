import sys; sys.path.insert(0,'/home/user/res/research/three')
from base3 import *
X=best(); X.to_parquet('/tmp/e8/raw/t3/best.parquet'); X=X.fillna(0)
def st_(x): e=np.cumprod(1+x); return dict(cagr=round(100*(e[-1]**(365/len(x))-1),2),arith=round(36500*x.mean(),2),sh=round(x.mean()/x.std()*365**.5,3),dd=round(100*(e/np.maximum.accumulate(np.r_[1,e])[1:]-1).min(),2),n=len(x))
for a,b in (('2020-01-01','2025-06-26'),('2016-01-01','2025-06-30'),('2015-10-01','2025-06-30'),('2020-01-01','2025-06-30'),('2015-01-01','2025-06-30')): print(a,b,st_(X.best[a:b].values))
