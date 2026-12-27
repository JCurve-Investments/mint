import sys; sys.path.insert(0,'/home/user/mint/research/refine/bench')
import dd, blind_engine as B, numpy as np, pandas as pd
M=dd.real(); m=dd.mint(M); c=dd.rf(M)
D=B.load('/tmp/ext'); r=B.mint(D,extra=True); r0=B.mint(D); bl=B.bill_daily(D['tbill'],r.index,B.BASE)
p=pd.Series(M.p6[:-1],M.t6[:-1]); 
def lr(M):
    s=np.zeros(4*M.n); q=pd.Series(M.p6[:-1]); own=q<q.shift(0).rolling(1).mean()
    for h in range(4): z=q.iloc[h::4]; s[h::4]=(z<z.rolling(200).mean()).values
    return s
for w in (('2015-10-01','2025-06-30'),('2020-01-01','2025-06-26')):
    a=dd.account(M,m,start=w[0],end=w[1]); k=dd.metrics(a,c[w[0]:w[1]]); print(w,'bench',{q:round(k[q],2) for q in('cagr','maxdd','sharpe','sharpe_over_cash','sortino')},'blind all costs',B.stats(r,bl,w),'blind published basis',B.stats(r0,bl,w), 'corr',round(np.corrcoef(a.reindex(r[w[0]:w[1]].index),r[w[0]:w[1]])[0,1],4))
x=dd.account(M,m,parts=True,start='2020-01-01',end='2025-06-26'); print((x.drop(columns=['wb','wg','rb','rg']).mean()*36500).round(2).to_dict(), x[['wb','wg']].mean().round(3).to_dict())
