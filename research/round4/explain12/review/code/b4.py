import b3; from b3 import *
top=np.full(Z.shape,False)
for j,k_ in enumerate(K):
    if k_ in rk: top[j]=(rk[k_]<=20).values
top[0]=True; szz=np.array([np.nan if k_ not in lq else np.nanmean(lq[k_]) for k_ in K]); szz=np.where(np.isfinite(szz),szz,6.); szs=np.array([(np.nanmean(np.where(top[j],lq[k_],np.nan)) if k_ in lq else np.nan) for j,k_ in enumerate(K)]); szs=np.where(np.isfinite(szs),szs,7.5)
b3.IDIO=True; print('own-noise inflation 1.15, shared-noise inflation as measured')
for a,s in(('2010',0.),('2015-10-01',.1)):
    fit(Z2,a=a,shift=s,name=f'all {a}'); fit(Z2,a=a,shift=s,cov=szz,name=f'all size slope {a}'); fit(Z2,sel=np.r_[0,1+np.flatnonzero(T1[1:]>=1000)],a=a,shift=s,name=f'3y+ {a}'); fit(np.where(top,Z2,np.nan),a=a,shift=s,mind=250,name=f'top20 then {a}'); fit(np.where(top,Z2,np.nan),a=a,shift=s,mind=250,cov=szs,name=f'top20 then, slope {a}')
fit(Z,a='2010',name='as-is rule all'); fit(Z,a='2015-10-01',shift=.1,name='as-is rule all')
dead=np.array([ser[k][0][-1]<T('2025-06-01') for k in K]); S=np.array([SH(z[np.isfinite(z)]) for z in Z2]); print('dead coins mean S',S[dead].mean().round(2),'live',S[1:][~dead[1:]].mean().round(2))
q=[np.nanmean(S[1:][(szz[1:]>=l)&(szz[1:]<h)]) for l,h in((0,6),(6,6.5),(6.5,7),(7,7.5),(7.5,8),(8,10))]; print('mean S by log volume band <6,6-6.5,..,>8',np.round(q,2),[int(((szz[1:]>=l)&(szz[1:]<h)).sum()) for l,h in((0,6),(6,6.5),(6.5,7),(7,7.5),(7.5,8),(8,10))])
# gold
def gr(s,ann=252.,cost=.0010,tgt=.12):
    s=s.dropna(); c=s.reindex(pd.date_range(s.index[0],s.index[-1])).ffill(); sg=(c.rolling(50).mean()>c.rolling(200).mean()).reindex(s.index).astype(float).values; v=evol(s.values); H=book(s.values,sg,np.nan_to_num(v,nan=.01),np.zeros(len(s),bool),tgt,252.,False,False,.15,True)[0]; tb=bl.reindex(s.index,method='ffill').fillna(0).values/100/252; r=np.r_[0,s.values[1:]/s.values[:-1]-1]; h=np.r_[0,H[:-1]]; return pd.Series(h*(r-tb)-np.abs(np.diff(H,prepend=0))*cost,s.index).iloc[200:]
bl=rd(RAW+'t3/dtb3.csv').iloc[:,0].pipe(pd.to_numeric,errors='coerce').ffill()
gf=rd(RAW+'b1/GCF.csv').close.dropna(); z=gr(gf,cost=.0032); s2=lambda x:x.mean()/x.std()*252**.5
for a,b in(('2001','2015-09'),('2015-10','2025-06'),('2001','2025-06')): print('gold',a,b,'S %.2f'%s2(z[a:b]),'se %.2f'%((((z[a:b].index[-1]-z[a:b].index[0]).days/365.25))**-.5))
E_=rd(RAW+'mind/etf22.csv'); G=pd.concat([gr(E_[c].dropna(),cost=.0005).rename(c) for c in E_],axis=1); g_=pd.concat([z.rename('GOLD'),G],axis=1); C_=g_.corr().values; S=np.array([s2(g_[c].dropna()) for c in g_]); T_=g_.notna().sum().values/252; n=len(S); R=C_/1.; F=g_.notna().values.astype(float); ov=F.T@F/252; Sig=np.nan_to_num(R)*ov/np.outer(T_,T_)*1.15; w_,U=np.linalg.eigh(Sig); Sig=(U*np.maximum(w_,1e-3))@U.T
print('other funds mean S %.2f'%S[1:].mean(),dict(zip(g_,S.round(2))))
rs=[]; grid=np.arange(0,1.01,.02)
for t in grid:
    V=Sig+(t*t+1e-9)*np.eye(n); Vi=np.linalg.inv(V); o=np.ones(n); A=o@Vi@o; m=o@Vi@S/A; r=S-m; ll=-.5*(np.linalg.slogdet(V)[1]+np.log(A)+r@Vi@r); lam=Vi[:,0]*t*t; g=1-lam.sum(); rs.append((ll,m,m+lam@r,t*t-lam[0]*t*t+g*g/A))
rs=np.array(rs); w=np.exp(rs[:,0]-rs[:,0].max()); w/=w.sum(); th=w@rs[:,2]; print('gold hierarchical: group %.2f tau %.2f gold posterior %.2f sd %.2f'%(w@rs[:,1],w@grid,th,np.sqrt(w@(rs[:,3]+(rs[:,2]-th)**2))))
