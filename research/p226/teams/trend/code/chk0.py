from tl import *
import time; t=time.time()
a=btc(); r=Q.btc_run(data()[0], lambda q,h: Q.ref(q,True)); print('btc same', (a-r).abs().max())
n,k=account(lambda q,h: on_btc(q).astype(float), lambda c,h: gold_on(c).astype(float)); print('zero', (n-b.mint().best).abs().max(), k)
T=trades(); print(T.groupby('half').r.agg(['count','sum','mean'])); m=b.mint(); print(m.btc.sum()*4, m.gold.sum())
print(time.time()-t); t=time.time(); e=evidence(lambda c,on: rs(SIG)(c,on)); print(e, time.time()-t); t=time.time()
print(lab(rs(SIG)), time.time()-t)
