"""hierarchical model: BTC + other coins, linked errors, spread estimated"""
from c import *
RAW='/tmp/e8/raw/'
C=pd.read_parquet(RAW+'r4_plan/cm.parquet'); W=C.pivot(index='d',columns='s',values='p'); assert W.index.max()<END
B=pd.read_parquet(RAW+'income/coins.parquet',columns=['s','date','c','qv']); B.date=pd.to_datetime(B.date); B=B[B.date<END]
def cl(s): s=s.dropna(); s=s[s>0].asfreq('D').ffill(limit=5).dropna(); r=s.pct_change().clip(-.95,2).fillna(0); return s.index,np.cumprod(np.r_[1,1+r.values[1:]])
ser={'btc':cl(W.btc)}; size={'btc':np.nan}; mx={'btc':1}
bs=lambda s:s.replace('USDT','').lower().lstrip('1').lstrip('0') if s.startswith('1000') else s.replace('USDT','').lower()
for s,g in B.groupby('s'):
    a=bs(s)
    if a=='btc': size['btc']=np.log10(g.qv.median()); continue
    if len(g)<400 or g.c.pct_change().std()*19.1<.2 or g.qv.iloc[:90].median()<1e6: continue
    long=W[a].dropna() if a in W else None
    ser[a]=cl(long) if long is not None and len(long)>len(g) else cl(pd.Series(g.c.values.astype(float),pd.DatetimeIndex(g.date.values))); size[a]=np.log10(g.qv.iloc[:].median())
for a in W:
    if a in ser or W[a].notna().sum()<460 or W[a].pct_change(fill_method=None).std()*19.1<.2 or a in('maid',): continue
    if '_' in a: continue
    ser[a]=cl(W[a]); size[a]=5.5
cal=pd.date_range('2010-07-18','2025-06-30'); K=list(ser); Z=np.full((len(K),len(cal)),np.nan); Hd=Z.copy()
for j,k_ in enumerate(K):
    ix,p=ser[k_]; x,_=rule(p,c0=.0008 if k_=='btc' else .0015,c1=.02 if k_=='btc' else 0.); i=(ix[0]-cal[0]).days; x=x[60:]; Z[j,i+60:i+60+len(x)]=x; h=np.r_[0,p[1:]/p[:-1]-1][60:]; Hd[j,i+60:i+60+len(h)]=h
keep=[j for j in range(len(K)) if j==0 or (np.isfinite(Z[j]).sum()>=340 and np.nanstd(Z[j])>1e-4)]; Z=Z[keep]; Hd=Hd[keep]; K=[K[j] for j in keep]
np.savez(RV+'panel.npz',Z=Z.astype('f4'),Hd=Hd.astype('f4'),K=np.array(K),size=np.array([size[k] for k in K]))
print(len(K),'markets; ending before June 2025:',sum(ser[k][0][-1]<T('2025-06-01') for k in K))
def fit(sel,a='2010',b='2025-06-30',nb=1500,cov=None,verbose='',shift=0.,grid=np.arange(0,1.001,.02),btc=True):
    m=(cal>=T(a))&(cal<=T(b)); z=Z[sel][:,m]; F=np.isfinite(z); T_=F.sum(1); ok=(T_>=340)&(np.nanstd(np.where(F,z,np.nan),axis=1)>1e-4); ok[0]=True; sel=np.array(sel)[ok]; z=z[ok]; F=F[ok]; T_=T_[ok]
    z=np.where(F,z,0); sd=np.sqrt((z**2).sum(1)/T_-(z.sum(1)/T_)**2); u=z/sd[:,None]; S=u.sum(1)/T_*YR**.5
    # block covariance of sampling errors, demeaned within each market
    e=np.where(F,u-(u.sum(1)/T_)[:,None],0); n=e.shape[1]; L=91; cs=np.c_[np.zeros(len(e)),np.cumsum(np.c_[e,e[:,:L]],1)]; blk=cs[:,L:L+n]-cs[:,:n]     # overlapping block sums
    Sig=blk@blk.T/L/np.outer(T_,T_)*YR                      # Newey-West-like long-run covariance
    Sig=.9*Sig+.1*np.diag(np.diag(Sig)); d=np.arange(len(S)); X=np.ones((len(S),1)) if cov is None else np.c_[np.ones(len(S)),cov[sel]-cov[0]]
    y=S.copy(); y[0]-=shift; res=[]
    def go(t2,use):
        V=Sig[np.ix_(use,use)]+t2*np.eye(len(use)); Vi=np.linalg.inv(V); A=X[use].T@Vi@X[use]; bh=np.linalg.solve(A,X[use].T@Vi@y[use]); r=y[use]-X[use]@bh; ll=-.5*(np.linalg.slogdet(V)[1]+np.linalg.slogdet(A)[1]+r@Vi@r); return ll,bh,A,Vi,r
    use=np.arange(len(S)) if btc else np.arange(1,len(S)); LL=[];MU=[];TH=[];SDD=[];mus=[]
    for t in grid:
        ll,bh,A,Vi,r=go(t*t,use); LL.append(ll); mus.append((bh[0],np.linalg.inv(A)[0,0]))
        al=np.arange(len(S)); _,bh2,A2,Vi2,r2=go(t*t,al); c0=np.zeros(len(S)); c0[0]=t*t; lam=Vi2@c0; th=bh2[0]+lam@r2; g=X[0]-X.T@lam; vv=t*t-c0@lam+g@np.linalg.solve(A2,g); TH.append(th); SDD.append(vv)
    w=np.exp(np.array(LL)-max(LL)); w/=w.sum(); TH=np.array(TH); SDD=np.array(SDD); mu=np.array(mus); th=w@TH; sdv=np.sqrt(w@(SDD+(TH-th)**2)); mm=w@mu[:,0]; ms=np.sqrt(w@(mu[:,1]+(mu[:,0]-mm)**2)); tm=w@grid; zt=(y[0]-mm)
    print(f'{verbose:48s} n={len(S):3d} btc own {y[0]:.2f} (se {Sig[0,0]**.5:.2f}) coin mean {S[1:].mean():.2f}; group mean {mm:.2f} (se {ms:.2f}); tau {tm:.2f} [mode {grid[w.argmax()]:.2f}, 90% to {grid[np.searchsorted(np.cumsum(w),.95)]:.2f}]; BTC posterior {th:.2f} (sd {sdv:.2f})'); return dict(th=th,sd=sdv,mu=mm,tau=tm,grid=grid,TH=TH,w=w)
al=np.arange(len(K)); sz=np.array([size[k] for k in K]); T1=np.isfinite(Z).sum(1)
if __name__=='__main__':
    for sh_ in(0.,.10,.2): fit(al,verbose=f'all, btc 2010-25, shift {sh_}',shift=sh_)
    fit(al,a='2015-10-01',verbose='all, from 10-2015'); fit(al,a='2015-10-01',shift=.1,verbose='all, from 10-2015, shift .1'); fit(al,a='2015-10-01',shift=.1,btc=False,verbose=' same, tau from other coins only')
    fit(al,a='2017-08-01',verbose='all, from 8-2017'); fit(al,a='2020-01-01',verbose='from 2020'); fit(al,b='2019-12-31',verbose='to 2019')
    lg=np.r_[0,1+np.flatnonzero(T1[1:]>=1500)]; fit(lg,verbose='only 4+ years history'); fit(lg,a='2015-10-01',shift=.1,verbose='only 4+ years, from 10-2015 shift .1')
    fit(al,cov=np.nan_to_num(sz,nan=5.5),verbose='size covariate'); fit(al,a='2015-10-01',shift=.1,cov=np.nan_to_num(sz,nan=5.5),verbose='size covariate from 10-2015 shift .1')
    old=['ltc','xrp','eth','doge','xmr','dash','etc','bch','bnb','ada','link','xlm','trx','eos','neo','zec','sol','dot','iota']; o=np.r_[0,[K.index(k) for k in old if k in K]].astype(int); print(dict(zip([K[i] for i in o],[round(float(SH(Z[i][np.isfinite(Z[i])])),2) for i in o]))); fit(o,verbose='large coins'); fit(o,a='2015-10-01',shift=.1,verbose='large coins 10-2015 shift')
    # decomposition: rule Sharpe on own hold Sharpe
    S=np.array([SH(z[np.isfinite(z)]) for z in Z]); Hh=np.array([SH(z[np.isfinite(z)]) for z in Hd]); wt=np.sqrt(T1); q=T1>=700; A_=np.c_[np.ones(q.sum()),Hh[q]]; b_=np.linalg.lstsq(A_*wt[q][:,None],S[q]*wt[q],rcond=None)[0]; print('rule S = %.2f + %.2f * hold S (coins, 2y+); btc hold %.2f rule %.2f fitted %.2f'%(*b_,Hh[0],S[0],b_@[1,Hh[0]]),'coins hold mean',Hh[1:].mean().round(2))
    # own btc: yearly windows
    x=pd.Series(Z[0],cal).dropna(); h=pd.Series(Hd[0],cal).dropna(); t=pd.DataFrame(dict(S=x.groupby(x.index.year).apply(lambda v:SH(v.values)),H=h.groupby(h.index.year).apply(lambda v:SH(v.values)))); print(t.round(2).T.to_string())
