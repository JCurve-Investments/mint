from h1 import *
X=returns(); x,pos=reward(X); P,G=pool(x); P=P[P[P.isna()].index[-1]+1:]
v=lambda n:((X**2).where(X.notna()).rolling(n,min_periods=int(.8*n)).mean())**.5
mov=((X.abs()>1e-9)&X.notna()).astype(float).rolling(60).sum(); W=np.log(v(12)/v(60)).where(mov>=45).replace([np.inf,-np.inf],np.nan); V=pd.DataFrame({k:W[k].mean(axis=1).where(W[k].notna().sum(axis=1)>=3) for k in G}).mean(axis=1).shift(2)      # shift 2: target begins month t, state to the end of t-2
def go(r,s,lab,h=3,n=5000):
    s=s.reindex(r.index); c=np.r_[0,np.cumsum(r.values)]; t=np.arange(0,len(r)-h+1,h); Y=c[t+h]-c[t]; S=s.values[t]; ok=S==S; rk=lambda a:pd.Series(a).rank().values; l=np.corrcoef(S[ok],Y[ok])[0,1]; k=np.corrcoef(rk(S[ok]),rk(Y[ok]))[0,1]; g=np.random.default_rng(2); y=Y[ok]; m=len(y)//4; B=y[:4*m].reshape(m,4); z=np.array([np.corrcoef(S[ok][:4*m],B[g.permutation(m)].ravel())[0,1] for _ in range(n)]); print(f'{lab:28s} n {ok.sum()} link {l:+.3f} rank {k:+.3f} error {z.std():.3f} p {2*min((z>=l).mean(),(z<=l).mean()):.3f}; reward a year by third of the state',[round(float(np.mean(q)*4),2) for q in (y[S[ok]<=np.quantile(S[ok],1/3)],y[(S[ok]>np.quantile(S[ok],1/3))&(S[ok]<=np.quantile(S[ok],2/3))],y[S[ok]>np.quantile(S[ok],2/3)])])
go(P[:'1984-12'],V,'H1b to 1984'); go(P['1985-01':],V,'1985 on'); go(P,V,'all')
# common or own lasting part: three-year blocks
def comp(x,a,b,n=36):
    y=x[a:b]; k=len(y)//n; S=np.stack([y.iloc[i*n:(i+1)*n].mean().where(y.iloc[i*n:(i+1)*n].notna().sum()>=30).values*12 for i in range(k)]); mu=np.nanmean(S); S=S-mu
    def est(ix):
        o=[];c=[]
        for i in ix:
            u,w=S[i],S[i+1]; ok=(u==u)&(w==w); 
            if ok.sum()<4: continue
            M=np.outer(u[ok],w[ok]); d=np.trace(M)/ok.sum(); e=(M.sum()-np.trace(M))/(ok.sum()**2-ok.sum()); o.append(d); c.append(e)
        return np.mean(o),np.mean(c)
    g=np.random.default_rng(3); a0=est(range(k-1)); z=np.array([est(g.integers(0,k-1,k-1)) for _ in range(1000)]); f=lambda q:np.sign(q)*abs(q)**.5
    print(f'{a}-{b} blocks {k}: mean reward of one market {mu:+.2f}; lasting variance same market {a0[0]:+.3f} ({z[:,0].std():.3f}), other markets (common) {a0[1]:+.3f} ({z[:,1].std():.3f}); as spread {f(a0[0]):+.2f}, {f(a0[1]):+.2f}; upper two errors {f(a0[0]+2*z[:,0].std()):.2f}, {f(a0[1]+2*z[:,1].std()):.2f}')
comp(x,'1857-07','1984-12'); comp(x,'1985-01','2025-06'); comp(x,'1857-07','2025-06')
d=P.groupby(P.index.year//10*10).agg(lambda q:q.mean()*12); d=d[[y for y in d.index if y>=1860]]; print('pool by decade',d.round(2).to_dict(),'variance',round(d.var(),3),'expected from noise',round(float((P.std()**2*12)/10),3))
n=x.notna().sum(axis=1); z=x[n>=20].corr(min_periods=60).values; z=z[np.triu_indices(len(z),1)]; print('mean link between markets\' monthly rewards',round(float(np.nanmean(z)),3),'so many markets count as at most',round(1/np.nanmean(z),0))
