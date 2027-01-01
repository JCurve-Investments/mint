"""After the exam (shown, cannot pass): the two count sources on the very same breaks."""
from act import *
e=pd.read_pickle('/tmp/g7/tk/ev_XAUUSD.pkl'); x=old(); o=events(world(x[x.index>='2015-06-01'])); m=e.merge(o,on='D',suffixes=('','o')); m=m[(m.s==m.so)]; print('same-session breaks',len(m),'within 5 min',((m.t-m.to).abs()<=5).mean())
k=m[(m.t-m.to).abs()<=5]; k=k.dropna(subset=['qA','qAo','qV','qVo','y5']); print(k[['qA','qAo','qV','qVo','y5','y5o']].corr().round(3))
led('why','bA Dukascopy, matched','same breaks',slope(k,['qA','qV'],'y5'),'shown'); led('why','bA old counts, matched','same breaks',slope(k,['qAo','qVo'],'y5'),'shown'); k['q']=(k.qA+k.qAo)/2; led('why','bA mean of both','same breaks',slope(k,['q','qV'],'y5'),'shown')
print('size missing by year',e.S.isna().groupby(e.D.dt.year).sum().to_dict())
d=pd.read_pickle('/tmp/g7/tk/ev_dev.pkl'); d['m']='d'; f=e.copy(); f['m']='x'; led('why','bA both periods','gold 2004-25',slope(pd.concat([d,f]),['qA','qV'],'y5'),'shown'); 
for y in('A','V'): print('link of raw',y,'with its own value at the next break',round(e[y].corr(e[y].shift()),2))
