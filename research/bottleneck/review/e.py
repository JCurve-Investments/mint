import sys,time;sys.path[:0]=['/tmp/e8/review3','/home/user/wt/e8/research/bottleneck']
from tests import *
import base,tests
t0=time.time()

g,days=R_gold();on=BASE("A0","gold",R_px()[None])[0]>0
for n,x,st in(('M3',x3(),'2006-01-01'),('M1',x1(),'2008-01-01')):
    for nm,f in(('asis',x.reindex(days,method='ffill',limit=6).shift(1)),('noextra lag',x.reindex(days,method='ffill',limit=6)),('5d mean',x.rolling(5).mean().reindex(days,method='ffill',limit=6).shift(1)),('const half',pd.Series(-1.,days)),('alternating weekly',pd.Series(np.where((np.arange(len(days))//7)%2,1.,-1.),days))):
        w=np.where(on,np.where(f<0,.5,1.),0.);k=slice(st,None);nf=int(np.abs(np.diff(f.values<0))[on[1:]].sum()/((days[-1]-pd.Timestamp('2001-01-01')).days/365))
        print(n,nm,'flips/yr',nf,{c:round(P1.gain(g(None,c)[k].values,g(w,c)[k].values),2) for c in(0,1,2)},flush=True)
    # sign-check: base default vs own base signal
    print(n,'base via own signal',round(P1.gain(g(None,1)[k].values,g(np.where(on,1.,0.),1)[k].values),2))
Z0=pd.read_csv(f"{RAW}/etf22b.csv",index_col=0,parse_dates=True).sort_index().ffill(limit=5);r=Z0.pct_change();iv=(1/r.rolling(60).std()).where(Z0.rolling(200).mean().notna());w0=(iv.div(iv.sum(axis=1),axis=0)*(Z0.rolling(50).mean()>Z0.rolling(200).mean())).fillna(0);x=clue_of(Z0).reindex(columns=Z0.columns);w1=w0*np.where(x<0,.5,1.)
for c in(0,.0005,.001):
    f=lambda w:(lambda h:pd.Series((h*r.fillna(0).values).sum(1)-np.abs(np.diff(h,axis=0,prepend=h[:1])).sum(1)*c,Z0.index)["2008-01-01":].values)(w.shift(2).fillna(0).values)
    print('M4e cost',c,'(no cash interest)',P1.gain(f(w0),f(w1)))
print(time.time()-t0)
