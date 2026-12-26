import numpy as np,pandas as pd,glob,os
P='/home/user/w/data/r2/releases/'; T0=int(pd.Timestamp('2017-08-01').timestamp()//60); T1=int(pd.Timestamp('2025-07-01').timestamp()//60)
SPLIT=pd.Timestamp('2023-01-01',tz='UTC')
def arr(c):
    """5 x minutes: open high low close quote-volume, gaps carried forward (volume 0)."""
    f=P+f'{c}.npy'
    if not os.path.exists(f):
        A=np.full((5,T1-T0),np.nan,'f4'); A[4]=0
        for g in sorted(glob.glob(P+f'px/{c}-*.npz')):
            z=np.load(g); i=z['t']-T0; k=(i>=0)&(i<T1-T0); A[:4,i[k]]=z['p'][k].T; A[4,i[k]]=z['v'][k]
        cl=pd.Series(A[3]).ffill().values; miss=np.isnan(A[0]); A[3]=cl
        for j in range(3): A[j][miss]=cl[miss]
        np.save(f,A)
    return np.load(f,mmap_mode='r')
def ix(t): return (pd.DatetimeIndex(t).as_unit('s').asi8//60).astype(int)-T0
def ret(A,i,a,b):
    """log return in bp from minute a to minute b after the event (opens)"""
    n=A.shape[1]; i=np.asarray(i); j=np.clip(i+b,0,n-1); r=1e4*(np.log(A[0][j].astype(float))-np.log(A[0][np.clip(i+a,0,n-1)].astype(float))); r[(i+b>=n)|(i+a<0)]=np.nan; return r
def slip(A,i,b,c):
    """entry slip in bp: larger of 1 (gold token 5) and 10% of the entry minute's range; exit 1 (5)"""
    m=5. if c=='PAXG' else 1.; i=np.asarray(i)+b; i=np.clip(i,0,A.shape[1]-1); rg=1e4*(A[1][i]/A[2][i]-1); return np.maximum(m,.1*rg)+m
def fee(c): return 10. if c=='BTC' else 20.
def cl(x,t):
    """mean, error by calendar week clusters"""
    x=np.asarray(x,float); k=np.isfinite(x); x=x[k]; w=pd.DatetimeIndex(t)[k].tz_convert(None).to_period('W').astype(str) if len(x) else []
    if len(x)<3: return np.nan,np.nan,len(x)
    m=x.mean(); g=pd.Series(x-m).groupby(np.asarray(w)).sum(); G=len(g); return m,np.sqrt((g**2).sum()*G/(G-1))/len(x),len(x)
def slope(s,r,t):
    s,r=np.asarray(s,float),np.asarray(r,float); k=np.isfinite(s)&np.isfinite(r); s,r=s[k],r[k]; w=pd.DatetimeIndex(t)[k].tz_convert(None).to_period('W').astype(str)
    if len(s)<8: return np.nan,np.nan,len(s),np.nan
    x=s-s.mean(); b=(x*r).sum()/(x*x).sum(); e=r-r.mean()-b*x; g=pd.Series(x*e).groupby(np.asarray(w)).sum(); G=len(g)
    return b,np.sqrt((g**2).sum()*G/(G-1))/(x*x).sum(),len(s),np.corrcoef(s,r)[0,1]**2
def rule_B(s,r60,t,n=24,mn=12):
    """sign of the past slope: only events whose 60 minutes ended before this one"""
    out=np.zeros(len(s)); T=pd.DatetimeIndex(t)
    for j in range(len(s)):
        k=np.where((T<T[j]-pd.Timedelta(hours=2))&np.isfinite(r60))[0][-n:]
        if len(k)>=mn: out[j]=np.sign(np.polyfit(np.asarray(s)[k],np.asarray(r60)[k],1)[0])
    return out
