"""Builds bank.npz (standardised real moves up to 30 June 2025). Run once: python3 build_bank.py. exam6.py only needs bank.npz."""
import sys; sys.path.insert(0,'/home/user/mint/research/engines')
import numpy as np, pandas as pd, real, spec
O={}; f=np.float32
def std(p):  # log move per day over the swing known before it
    r=np.diff(np.log(p)); v=spec.evol(p)[:-1]; return r,v
W=real.btc(); p=W['p']; assert W['days'][-1]<pd.Timestamp('2025-07-01'); q=p[::4]; _,v=std(q); D=len(v); s=77  # from Oct 2015
R=np.diff(np.log(p)).reshape(-1,4)[:D]; U=(np.minimum(R.ravel(),0)-np.log(np.maximum(W['lo'][:D*4],.2))).reshape(-1,4)
O['btc_z']=(R/v[:,None])[s:].astype(f); O['btc_u']=np.clip(U/v[:,None],0,8)[s:].astype(f); O['btc_v']=np.log(v)[s:].astype(f)
y=real.panel(); assert y.date.max()<pd.Timestamp('2025-07-01')
bad={'^VIX','^IRX','ZT=F','ZF=F','USDINR=X','USDTRY=X','GLD','GDXJ'}
names=[m for m in y.m.unique() if ('=' in m or '^' in m or m in('DX-Y.NYB','XLE','XLF','XLU','SMH','IBB','XBI','EWQ','EWN','GE','INTC','AAPL','XOM','NEM','FCX','AA','C','MU')) and m not in bad]
keep=[]
for m in names:
    g=y[(y.m==m)&(y.c>0)]; 
    if len(g)<3500: continue
    c=g.c.values.astype(float); r,v=std(c); l=np.log(np.clip(g.l.values[1:]/c[:-1],.3,2)); ok=np.arange(len(r))>=60; v=np.maximum(v,np.nanmedian(v)*.15)
    z=np.clip(r/v,-9,9); u=np.clip(np.minimum(r,0)-l,0,None)/v; u=np.where(np.isfinite(u),u,0).clip(0,4)
    k=m.replace('=','_').replace('^','_'); O[k+'_z']=z[ok].astype(f); O[k+'_u']=u[ok].astype(f); O[k+'_v']=np.log(v[ok]).astype(f); keep.append(k)
i=y[y.m=='^IRX']; O['irx']=np.clip(i.c.values/100-.0025,0,None).astype(f); O['names']=np.array(keep)
np.savez_compressed('/home/user/exam6/bank.npz',**O); print(len(keep),keep)
