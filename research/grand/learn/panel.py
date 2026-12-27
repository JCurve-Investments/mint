"""Real panel: 21-session periods. Saves /home/user/w/run/learn/panel_{main,fut}.pkl"""
import numpy as np,pandas as pd
END=pd.Timestamp('2025-07-01'); H=21
CL=['w1','m1','m3','m6','m12','hi','volchg','calm']; TURN=np.array([1,1,1,1,1,1,0,0],bool)
def build(fut=False):
    d=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','m','kind','c','adj'],filters=[('date','<',END)]); assert d.date.max()<END
    irx=d[d.m=='^IRX'].set_index('date').c
    d=d[((d.kind!='bench')|(d.m=='TLT'))&~d.m.isin(['USDTRY=X','GLD','GC=F'])&(d.adj>0)]; d=d[d.date.dt.dayofweek<5]
    if not fut: d=d[~d.m.str.endswith('=F')]
    kind=d.drop_duplicates('m').set_index('m').kind
    P=d.pivot(index='date',columns='m',values='adj'); Q=d.pivot(index='date',columns='m',values='c'); idx=pd.bdate_range(P.index[0],'2025-06-30'); P=P.reindex(idx); Q=Q.reindex(idx); m=P.columns; fx=np.array(['=X' in s for s in m]); fu=np.array(['=F' in s for s in m])
    L=np.log(P); lim=np.where(fx,.12,.35)
    F=L.ffill(limit=5); r=F.diff(); n=r.shift(-1); bad=(r.abs()>lim)&(n.abs()>lim)&(np.sign(r)!=np.sign(n))&((r+n).abs()<.15); L=L.mask(bad); F=L.ffill(limit=5); r=F.diff()
    r=r.where(~pd.DataFrame(np.tile(fu,(len(r),1)),r.index,m),r.clip(-.25,.25)); 
    dv=(r-np.log(Q.where(Q>0)).ffill(limit=5).diff()).abs(); r=r.mask((dv>.12)&(r.abs()>.12),0.)   # price and dividend-adjusted price disagree: spin-off error
    c=r.fillna(0).cumsum().where(F.notna())
    seen=L.notna(); v=(r.clip(-.8,.8)**2).ewm(halflife=40,min_periods=60,ignore_na=True).mean()**.5
    s=lambda k:((c-c.shift(k))/(v*k**.5)).clip(-3,3)
    C=dict(w1=s(5),m1=s(21),m3=s(63),m6=s(126),m12=s(252),hi=((c-c.rolling(252,min_periods=200).max())/(v*252**.5)).clip(-3,0)+.7,volchg=np.log(r.rolling(10,min_periods=5).std()/v).clip(-3,3),calm=-2*np.log(v/v.rolling(252,min_periods=100).median()).clip(-1.5,1.5))
    rf=(irx.reindex(idx).ffill().bfill()/100/252).values
    # common factor: equal-risk mean of daily moves in yesterday's volatility; trailing beta
    q=(r/v.shift(1)).clip(-6,6); f=q.mean(axis=1).fillna(0); mf=(f**2).ewm(halflife=126,min_periods=60).mean(); beta=(q.mul(f,axis=0)).ewm(halflife=126,min_periods=120,ignore_na=True).mean().div(mf,axis=0)
    t=np.arange(300,len(idx)-H-1,H); ok=(seen.rolling(300,min_periods=1).sum()>=250).values[t]&(r.abs().rolling(20).median()>0).values[t]
    cv=c.values; vt=v.values[t]; ok&=np.isfinite(vt)&(vt>.0005)&np.isfinite(cv[t+1])&np.isfinite(cv[t+1+H])&np.isfinite(C['m12'].values[t])&seen.rolling(5,min_periods=1).max().values.astype(bool)[t]&np.isfinite(beta.values[t])
    crf=np.cumsum(rf); ret=np.expm1(np.clip(cv[t+1+H]-cv[t+1],-2,1.5))-np.where(fx,0,(crf[t+1+H]-crf[t+1])[:,None])
    X=np.stack([C[k].values[t] for k in CL],2); X=np.where(ok[...,None],np.nan_to_num(X),np.nan)
    pv=vt*H**.5; ret=np.where(ok,ret,np.nan); B=np.where(ok,beta.values[t],np.nan)
    y=ret/pv; fac=np.nansum(y,1)/np.maximum(np.nansum(B,1),1e-9)         # factor pay of the period in volatility units
    cost=np.where(fx,.0004,.0005)
    cls=np.where(fx,'fx',np.where(np.array([a[0]=='^' for a in m]),'index',np.where(fu,'fut',np.array([str(kind[a]) for a in m]))))
    g=np.random.default_rng(11); half=np.zeros(len(m),bool)
    for k in np.unique(cls): j=g.permutation(np.flatnonzero(cls==k)); half[j[:len(j)//2]]=True
    return dict(X=X.astype('float64'),ret=ret,v=pv,B=B,fac=fac,cost=cost,cls=cls,m=np.array([str(a) for a in m]),train=half,date=idx[t],end=idx[t+1+H])
if __name__=='__main__':
    for n,f in (('main',False),('fut',True)):
        z=build(f); assert z['end'].max()<END; pd.to_pickle(z,f'/home/user/w/run/learn/panel_{n}.pkl'); ok=np.isfinite(z['ret'])
        print(n,z['X'].shape,ok.sum(),dict(zip(*np.unique(z['cls'],return_counts=True))),'first/last',z['date'][0],z['end'][-1],'live 1990/2005/2020',ok[[60,240,420]].sum(1))
        y=z['ret']/z['v']; print(' y sd',np.nanstd(y),'max|y|',np.nanmax(abs(y)),'nan clue',np.isnan(z['X'][ok]).sum(),'beta',np.nanpercentile(z['B'],[1,50,99]).round(2)); a=np.where(np.isfinite(y),abs(y),0); i=np.argsort(a.ravel())[-6:]; print([(z['m'][k%y.shape[1]],str(z['date'][k//y.shape[1]])[:10],round(y.ravel()[k],1),round(z['ret'].ravel()[k],2)) for k in i])
