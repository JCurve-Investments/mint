"""Shared parts: data, plan calibration, histories. Nothing after 30 June 2025."""
import sys,os; sys.path.insert(0,'/home/user/mint/research/engines')
import numpy as np,pandas as pd
H='/home/user/mint/research/'; T3='/mnt/project-files/track3/'
A,Z='2015-10-01','2025-06-30'; YRS=365.
def load(phase=None):
    """daily table by calendar day: g_* = result of the half without interest, idle_* = share of the half that earns T-bills, held, tb, incomes above T-bills"""
    I=pd.date_range(A,Z); X=pd.DataFrame(index=I)
    for a in('btc','gold'):
        b=pd.read_csv(H+f'bottle2/base_{a}.csv',index_col=0,parse_dates=True) if a=='gold' or phase is None else phase
        n=365. if a=='btc' else 252.; idle=1-b.held.clip(0,1); X['g_'+a]=(b.e1-idle*b.tb).reindex(I).fillna(0.); X['idle_'+a]=idle.reindex(I).ffill().bfill(); X['held_'+a]=b.held.reindex(I).ffill().bfill()
        if a=='btc': X['tb']=b.tb.reindex(I).ffill().fillna(0.)
    for k,f in dict(dips='track2_INDEX-DIPS',carry='track2_Q8-CARRY',breadth='track2_BREADTH1',monthend='track2_V2-MONTHEND',cat='track3_CATASTROPHE-SHRIX',merger='track3_MERGER-MERFX',float='track3_FLOATING-FLOT').items():
        X[k]=pd.read_csv(T3+f+'.csv',index_col=0,parse_dates=True).iloc[:,0].reindex(I).fillna(0.)
    c=pd.read_csv(H+'grand3/crash/out/daily_bo.csv',index_col=0,parse_dates=True); X['crash']=c.b_C.reindex(I).fillna(0.)
    y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','m','c'],filters=[('m','==','SPY')]); s=y.set_index(pd.to_datetime(y.date).values.astype('datetime64[ns]')).c.sort_index()[:Z]; X['shares']=s.pct_change().reindex(I).fillna(0.)-X.tb
    return X
STREAM=['dips','carry','breadth','monthend']; FUND=['cat','merger','float']
VAL=dict(dips=2.2,carry=1.7,breadth=1.2,monthend=.2,cat=1.5,merger=.8,float=.4)          # points a year per 10% swing (streams) or on own money (funds), before the rare loss
RARE=dict(cat=(.03,.25),merger=(.03,.10),float=(.03,.03)); VSD=dict(dips=2.7,carry=2.7,breadth=2.7,monthend=2.7,cat=1.5,merger=.6,float=.2,crash=.12,shares=3.)
def calib(X,T0=.02,gold=.06,both=.14,sd=5.8):
    """arithmetic yearly result without interest of each half in the plan, and errors of the true level"""
    v=lambda x:x.var()*YRS; f=.5*(X.g_btc+X.g_gold); ig,ib=X.idle_gold.mean(),X.idle_btc.mean()
    mg=np.log1p(gold)+v(X.g_gold)/2-ig*T0; tot=np.log1p(both)+v(f)/2; mb=2*(tot-.5*(mg+ig*T0))-ib*T0
    sb,sg=X.g_btc.std()*YRS**.5,X.g_gold.std()*YRS**.5; k=(sd/100/1.14)/np.hypot(.5*sb*.31,.5*sg*.17); return dict(mb=mb,mg=mg,eb=k*.31*sb,eg=k*.17*sg,sb=sb,sg=sg,k=k)
def blocks(rng,n,T,L,B): k=T//B+1; s=rng.integers(0,L-B+1,(n,k)); return (s[:,:,None]+np.arange(B)).reshape(n,-1)[:,:T]
def stats(r,q=None):
    """r: histories x days (3650). dictionary of the measures"""
    w=np.cumprod(1+r,1,dtype=np.float64); Y=w[:,364::365]; y=Y/np.c_[np.ones(len(Y)),Y[:,:-1]]-1; L=y<0; pk=np.maximum(np.maximum.accumulate(w,1),1); dd=1-w/pk; f=dd.max(1)
    under=np.zeros(len(w),int); m=under.copy()
    for t in range(4,w.shape[1],5): u=dd[:,t]>1e-9; under=np.where(u,under+5,0); m=np.maximum(m,under)
    return dict(y=y,fall=f,wait=m/30.4,ret=w[:,-1]**(365/w.shape[1])-1)
def show(s):
    y,f=s['y'],s['fall']; L=y<0; p=lambda x:100*float(x)
    return dict(ret=p(np.median(s['ret'])),lose=p(L.mean()),two=p((L[:,1:]&L[:,:-1]).mean()),two10=p((L[:,1:]&L[:,:-1]).any(1).mean()),any10=p(L.any(1).mean()),num10=float(L.sum(1).mean()),avgloss=p(-y[L].mean()) if L.any() else 0,bad20=p(-np.quantile(y,.05)),fall=p(np.median(f)),fall20=p(np.quantile(f,.95)),wait=float(np.median(s['wait'])),wait20=float(np.quantile(s['wait'],.95)))
