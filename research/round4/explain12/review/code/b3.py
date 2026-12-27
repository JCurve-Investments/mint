"""structured linked errors (one shared crypto factor per day), like-for-like coin rule, point-in-time size"""
import b2; from b2 import *
qv=B.pivot_table(index='date',columns='s',values='qv').reindex(cal); qv.columns=[bs(c) for c in qv.columns]; qv=qv.loc[:,~qv.columns.duplicated()]
rk=qv.drop(columns=['btc']).rolling(90,min_periods=30).median().shift(1).rank(axis=1,ascending=False); lq=np.log10(qv.rolling(90,min_periods=30).median().shift(1))
# like for like: the coin is first mixed with cash down to Bitcoin's own swing, signal from the coin's own price
@njit
def twin(n0,p,s,k,c):
    n=len(p); q=np.ones(n)
    for i in range(1,n): q[i]=q[i-1]*max(1+k[i-1]*(p[i]/p[i-1]-1),.02)
    return q
Z2=np.full_like(Z,np.nan)
for j,k_ in enumerate(K):
    ix,p=ser[k_]; r=pd.Series(np.r_[0,p[1:]/p[:-1]-1]); vv=r.expanding(60).std().bfill().values*19.1; k=np.minimum(1,.70/np.maximum(vv,.1)) if k_!='btc' else np.ones(len(p)); q=twin(0,p,p,k,0); x,_=bk4(q,sig(p,30),evol(q),.4,.2,.85,.15,.03*(1 if k_=='btc' else .65),.0008 if k_=='btc' else .0010,.02 if k_=='btc' else 0.); i=(ix[0]-cal[0]).days+60; Z2[j,i:i+len(x)-60]=x[60:]
IDIO=False
def fit(Zs,sel=None,a='2010',b='2025-06-30',shift=0.,cov=None,name='',infl=None,mind=340,prior_tau=None,quiet=False,own=None,grid=np.arange(0,1.501,.03)):
    m=(cal>=T(a))&(cal<=T(b)); sel=np.arange(len(K)) if sel is None else np.array(sel); z=Zs[sel][:,m]; F=np.isfinite(z); T_=F.sum(1); sdd=np.array([np.nanstd(v) if np.isfinite(v).any() else 0 for v in z]); ok=(T_>=mind)&(sdd>1e-4); ok[0]=True; sel=sel[ok]; z=z[ok]; F=F[ok]; T_=T_[ok]
    z=np.where(F,z,0); mu_=z.sum(1)/T_; sd=np.sqrt((z**2).sum(1)/T_-mu_**2); S=mu_/sd*YR**.5; e=np.where(F,(z-mu_[:,None])/sd[:,None],0); ov=F.astype(float)@F.T; R=e@e.T/np.maximum(ov,1); n=len(S)
    iu=np.triu_indices(n-1,1); w=ov[1:,1:][iu]; rho=(R[1:,1:][iu]*w).sum()/w.sum(); rb=(R[0,1:]*ov[0,1:]).sum()/ov[0,1:].sum()
    if infl is None:                      # long-run variance over daily variance for the equal-weighted coin factor (91-day blocks) and for btc
        f=e[1:].sum(0)/np.maximum(F[1:].sum(0),1); f=f[F[1:].sum(0)>0]; cs=np.r_[0,np.cumsum(f)]; ic=np.mean((cs[91:]-cs[:-91])**2)/91/f.var(); f=e[0][F[0]]; cs=np.r_[0,np.cumsum(f)]; ib=np.mean((cs[91:]-cs[:-91])**2)/91/f.var()
    else: ic=ib=infl
    C_=rho*ov; C_[0,1:]=C_[1:,0]=rb*ov[0,1:]; C_[np.arange(n),np.arange(n)]=T_; g=np.sqrt(np.r_[ib,np.full(n-1,ic)]); Sig=C_*np.outer(g,g)/np.outer(T_,T_)*YR
    if IDIO: dd=Sig.diagonal().copy(); dd[1:]=(rho*ic+(1-rho)*1.15)/T_[1:]*YR; Sig[np.arange(n),np.arange(n)]=dd
    y=S.copy(); y[0]-=shift; X=np.ones((n,1)) if cov is None else np.c_[np.ones(n),cov[sel]-cov[0]]; LL=[];TH=[];VV=[];MU=[];MV=[]
    for t in grid:
        V=Sig+(t*t+1e-9)*np.eye(n); Vi=np.linalg.inv(V); A=X.T@Vi@X; Ai=np.linalg.inv(A); bh=Ai@X.T@Vi@y; r=y-X@bh; LL.append(-.5*(np.linalg.slogdet(V)[1]+np.linalg.slogdet(A)[1]+r@Vi@r)); c0=np.zeros(n); c0[0]=t*t; lam=Vi@c0; gg=X[0]-X.T@lam; TH.append(bh[0]+lam@r); VV.append(t*t-c0@lam+gg@Ai@gg); MU.append(bh[0]); MV.append(Ai[0,0])
    w=np.exp(np.array(LL)-max(LL)); w/=w.sum(); TH=np.array(TH);VV=np.array(VV);MU=np.array(MU); th=w@TH; s_=np.sqrt(w@(VV+(TH-th)**2)); mm=w@MU
    if not quiet: print(f'{name:50s} n={n-1:3d} btc {y[0]:.2f} (se {Sig[0,0]**.5:.2f}) coins {S[1:].mean():.2f} link {rho:.2f}/{rb:.2f} infl {ic:.2f}/{ib:.2f}; group {mm:.2f} (se {np.sqrt(w@(np.array(MV)+(MU-mm)**2)):.2f}) tau {w@grid:.2f} [mode {grid[w.argmax()]:.2f}, 95% {grid[min(np.searchsorted(np.cumsum(w),.95),len(grid)-1)]:.2f}] BTC posterior {th:.2f} (sd {s_:.2f})')
    return dict(th=th,sd=s_,mu=mm,tau=w@grid,S=S,sel=sel,w=w,TH=TH)
if __name__=='__main__':
    top=np.full(Z.shape,False)
    for j,k_ in enumerate(K):
        if k_ in rk: top[j]=(rk[k_]<=20).values
    top[0]=True; Zt=np.where(top,Z2,np.nan); top5=top.copy()
    szz=np.array([np.nan if k_ not in lq else np.nanmean(lq[k_]) for k_ in K]); szz=np.where(np.isfinite(szz),szz,6.); print('btc log volume',szz[0],'coins',np.percentile(szz[1:],[5,50,95]))
    for nm,Zs in(('MINT rule as is',Z),('like for like',Z2)):
        print('==',nm); fit(Zs,name='all coins, btc 2010+'); fit(Zs,a='2015-10-01',shift=.1,name='all, 10-2015+, less .10 selection'); fit(Zs,a='2020-01-01',shift=.1,name='all, 2020+'); fit(Zs,b='2019-12-31',name='all, to 2019')
        fit(Zs,cov=szz,name='size slope, btc 2010+'); fit(Zs,a='2015-10-01',shift=.1,cov=szz,name='size slope, 10-2015+')
        l=np.r_[0,1+np.flatnonzero(T1[1:]>=1500)]; fit(Zs,sel=l,name='4y+ history only')
        fit(np.where(top,Zs,np.nan),name='top 20 at the time, 2010+',mind=180); fit(np.where(top,Zs,np.nan),a='2015-10-01',shift=.1,name='top 20 at the time 10-2015+',mind=180); fit(np.where(top,Zs,np.nan),a='2015-10-01',shift=.1,name='top 20 at the time, 1y+',mind=365)
        fz=np.where(top,Zs,np.nan)[1:]; q=np.nanmean(fz/np.nanstd(fz,1,keepdims=True),0); q=q[np.isfinite(q)]; print('   pooled day-weighted Sharpe per coin top-20: %.2f'%(np.nanmean((fz/np.nanstd(fz,1,keepdims=True)))*YR**.5))
        print('   eth',SH(Zs[K.index('eth')][np.isfinite(Zs[K.index('eth')])]).round(2))
