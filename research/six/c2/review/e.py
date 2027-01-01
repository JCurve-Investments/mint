import numpy as np,pandas as pd
b=pd.read_parquet('/tmp/bk/flows/btc.parquet'); b=b[:'2025-06-30 23:59']; print(b.columns.tolist(),b.index[[0,-1]],b.index.tz)
i=b.index if b.index.tz is not None else b.index.tz_localize('UTC'); O=pd.Series(b.o.values,i.tz_convert('America/New_York').tz_localize(None)); O=O[~O.index.duplicated()]
from pandas.tseries.holiday import *
from pandas.tseries.holiday import AbstractHolidayCalendar,USMartinLutherKingJr,USPresidentsDay,GoodFriday,USMemorialDay,USLaborDay,USThanksgivingDay,Holiday,nearest_workday,sunday_to_monday
class H(AbstractHolidayCalendar):
    rules=[USMartinLutherKingJr,USPresidentsDay,GoodFriday,USMemorialDay,USLaborDay,USThanksgivingDay,Holiday('j4',month=7,day=4,observance=nearest_workday),Holiday('ju',month=6,day=19,observance=nearest_workday),Holiday('x',month=12,day=25,observance=nearest_workday),Holiday('n',month=1,day=1,observance=sunday_to_monday)]
def mk(a,z,wknd=False):
    hol=H().holidays('2017','2025-12-31').union([pd.Timestamp('2025-01-09')]); D=pd.bdate_range(a,z); D=D[~D.isin(hol)]
    q=lambda m:O.reindex(D+pd.Timedelta(minutes=m)).values
    d=pd.DataFrame(dict(p16=q(960),p55=q(955),p15=q(900),e=q(961),x=q(1020)),D); d['sig']=np.log(d.p55/d.p16.shift()); d['r']=1e4*np.log(d.x/d.e); d['pay']=-np.sign(d.sig)*d.r; return d.dropna()
def st(r): n=len(r); k=(r-r.mean()).groupby(r.index.to_period('M')).sum(); return n,round(r.mean(),2),round(max(r.std()/n**.5,(k**2).sum()**.5/n),2)
d=mk('2023-06-26','2025-06-30'); print('all',st(d.pay))
wk=d.index.isocalendar().week%2; print('even',st(d.pay[wk==0]),'odd',st(d.pay[wk==1]))
d['t']=pd.qcut(d.sig.abs(),3,labels=[0,1,2]); print('thirds',[st(d.pay[d.t==k]) for k in(0,1,2)])
a=d.sig.abs(); a=a/a.rolling(60,min_periods=20).median().shift(); k=a.notna(); print('thirds of own recent size',[st(d.pay[k][pd.qcut(a[k],3,labels=[0,1,2])==j]) for j in(0,1,2)])
# slope of pay on |sig| with HAC-free month clusters; top minus bottom
def slope(x,y):
    X=np.c_[np.ones(len(x)),x]; b=np.linalg.lstsq(X,y,rcond=None)[0]; u=y-X@b; m=pd.Series(range(len(x)),x.index).groupby(x.index.to_period('M')).indices; S=sum(np.outer(X[v].T@u.values[v],X[v].T@u.values[v]) for v in m.values()); B=np.linalg.inv(X.T@X); V=B@S@B; h=B@((X*u.values[:,None]).T@(X*u.values[:,None]))@B; return b[1],max(V[1,1],h[1,1])**.5
print('pay on |move| pct slope',slope(d.sig.abs()*100,d.pay)); hi,lo=d.pay[d.t==2],d.pay[d.t==0]; print('top-bottom',hi.mean()-lo.mean(),(st(hi)[2]**2+st(lo)[2]**2)**.5)
print('pay standardized by hour vol',[round((d.pay[d.t==k].mean()/d.r[d.t==k].std()),3) for k in(0,1,2)])
p=np.log(d.e/d.p55)*1e4; h=np.log(d.p55/d.p15)*1e4; r0=d.sig*1e4-h; X=np.c_[np.ones(len(d)),p,h,r0]; c=np.linalg.lstsq(X,d.r.values,rcond=None)[0]; u=d.r.values-X@c; B=np.linalg.inv(X.T@X); V=B@((X*u[:,None]).T@(X*u[:,None]))@B; print('reg push,hour,rest',c[1:].round(3),np.sqrt(np.diag(V))[1:].round(3))
# pre ETF years placebo, same definitions
for a,z in(('2018','2020-12-31'),('2021','2023-06-25')):
    try: q=mk(a,z); q['t']=pd.qcut(q.sig.abs(),3,labels=[0,1,2]); print(a,st(q.pay),[st(q.pay[q.t==k]) for k in(0,1,2)])
    except Exception as E: print(a,'none',E)
w=1/np.array([3.6,2.43])**2; print('combo',(w*[7.4,2.75]).sum()/w.sum(),w.sum()**-.5)
