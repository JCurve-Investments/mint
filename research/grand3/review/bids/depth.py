"""Old Kalshi tape, year to June 2025: how often does one YES-buying order in a contract-hour carry enough contracts to eat a book of depth Q before our price? Counts only orders of the dated contracts of rule N."""
import kalshi as K,poly as P,numpy as np,pandas as pd,json
k=K.ts>=1719792000;g,ts,p,n,y=[x[k] for x in(K.g,K.ts,K.p,K.n,K.y)]
new=np.r_[True,(g[1:]!=g[:-1])|(y[1:]!=y[:-1])|(ts[1:]-ts[:-1]>1)];o=np.cumsum(new)-1;sz=np.bincount(o,n);yb=y[new];print('orders',len(sz),'buying YES',yb.sum(),'in a year')
s=sz[yb];Y=pd.read_parquet(P.RUN+'k.parquet');Y=Y[Y.t0>=1719792000];b=Y.v0
for q in(0,100,500,1500,5000,16000,50000): print(q,'YES orders larger:',int((s>q).sum()),'| rule N orders whose size through the bid was larger:',int((b>q).sum()),'usd at 100 of those',round((np.minimum(100,.5*Y.v0)*Y.pnl/100)[b>q].sum()))
print('hour volume of dated contracts per day, contracts',n.sum()/365)
