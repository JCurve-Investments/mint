import sys,time;sys.path[:0]=['/tmp/e8/review3','/home/user/wt/e8/research/bottleneck']
from tests import *
import base,tests
t0=time.time()

s=pd.read_csv('/tmp/e8/review3/btc.csv',index_col=0,parse_dates=True).iloc[:,0];p=px6();a=books(p)["2018-01-01":END-D]
def go(K,lag=0,cost=1.):
    A,z=trend_book(s,K);x=(z-A).shift(lag);A0=a if cost==1 else books(p,None,cost)["2018-01-01":END-D];b=books(p,lambda h,q:np.where(on_signal(q),np.where(x.reindex(q.index,method='ffill',limit=3).values<0,.5,1.),0.),cost)["2018-01-01":END-D];return round(P1.gain(A0.values,b.values),2)
for K in [(21,63,126,252),(20,60,120,240),(22,66,132,264),(20,60,120,250),(19,58,120,245),(30,91,182,365),(30,60,90,180),(18,55,110,220),(25,70,140,260),(30,42,90,180)]:
    print('M4',K,go(K),flush=True)
print('cost0',go((21,63,126,252),0,0.),time.time()-t0)
