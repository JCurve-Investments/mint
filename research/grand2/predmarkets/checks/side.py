import sys;sys.path.insert(0,__file__.rsplit('/',2)[0])
from lib import *
t=cached('design').sort_values(['ticker','ts'],kind='stable'); py=np.where(t.yes,t.c,100-t.c); k=t.ticker.cat.codes.values; y=t.yes.values
dt=np.diff(t.ts.values).astype('timedelta64[us]').astype(float)/1e6
yr=t.ts.dt.year.values[1:]
for lim in(1,10,60,600):
    m=(k[1:]==k[:-1])&(dt<=lim)&(y[1:]!=y[:-1]); d=np.where(y[1:],1,-1)*(py[1:]-py[:-1])
    print('within',lim,'s, side changes:',m.sum(),'price of YES when YES taken less when NO taken: mean %.2f, share >0 %.2f, share <0 %.2f'%(d[m].mean(),(d[m]>0).mean(),(d[m]<0).mean()),{int(a):round(d[m&(yr==a)].mean(),2) for a in np.unique(yr)})
m=(k[1:]==k[:-1])&(dt<=60)&(y[1:]==y[:-1]);d=np.where(y[1:],1,-1)*(py[1:]-py[:-1]);print('same side repeats: mean move in the taker direction %.3f'%d[m].mean())
