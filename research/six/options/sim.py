from trend import *; import worlds; from spec import weights,PPD
a=sys.argv[1]; NP=int(sys.argv[2]); k=PPD[a]; y=YR[a]; g=np.random.default_rng(660001); Rz=worlds.recipes(a); gap=.038 if a=='btc' else .022; paths=[]
for b in range(NP):
    q=[];ir=[]
    for j in range(4):
        W=worlds.make(a,Rz[int(g.integers(len(Rz)))],b*10+j,660001); W=W[0] if isinstance(W,tuple) else W; p=np.asarray(W['p']); m=int(3*y)*k; r=np.diff(np.log(p)); q.append(r[-m:] if j else r)
    p=100*np.exp(np.r_[0,np.cumsum(np.concatenate(q))]); n=(len(p)-1)//k*k; p=p[:n+1]; D=n//k; Wj=dict(asset=a,p=p,ir=np.full(D,.03),fund=np.zeros(D)); w,_=weights(Wj); u=w['E1'][::k]; S=p[:-1][::k]; idx=pd.date_range('2000-01-01',periods=D); s=pd.Series(S,idx); own=ewv(s,y).bfill(); lg=(np.log(s).diff()**2).rolling(int(y),min_periods=30).mean().bfill()*y
    X=pd.DataFrame(dict(close=S,u=u,tb=.03/y,own=own,iv=np.sqrt(.5*own**2+.5*lg),day=1. if a=='btc' else 365/252),idx); X['ret']=np.r_[S[1:],p[-1]]/S-1; X['dv']=own/y**.5; X['carry']=.03; rv=((np.log(s).diff()**2).rolling(30 if a=='btc' else 21).mean().shift(-(30 if a=='btc' else 21))*y); X['rv']=rv; paths.append(X.iloc[int(.5*y):])
fk=np.sqrt(sum(p.rv.sum() for p in paths)/sum((p.iv**2)[p.rv.notna()].sum() for p in paths)); print(a,NP,'paths; factor for a fair price %.3f; day shape (kurtosis) %.0f'%(fk,np.mean([p.ret.kurt() for p in paths])))
G=lambda r,tb:100*y*np.log1p(np.maximum(r+tb,-.99)).mean(); O=[]
for X in paths:
    r0=twin(X,a); on=X.u.values>.05; ag=np.zeros(len(X))
    for i in range(len(X)): ag[i]=(ag[i-1] if i else 0)+1 if on[i] else 0
    tb=X.tb.values; o=dict(base=G(r0,tb),fall_base=fall(r0+tb)); uu,s=spells(X); bad=pd.Series(r0).groupby(s).transform('sum').values<0; bad&=on
    L={'W5 half 20d':twin(X,a,np.where(ag<=20,.5,1)*X.u.values)}
    for nm,add,sp in(('fair, no cost',0,0.),('measured gap',gap,.005)):
        for c in 'acp': X[c+'30']=X.iv*fk+add
        for F in('F1','F3','F5'): L[f'{F} {nm}']=run(X,a,form=F,sp=sp)[0]
    for m,r in L.items(): q=r0.std()/r.std(); o[m]=G(q*r,tb)-o['base']; o['dfall '+m]=fall(q*r+tb)-o['fall_base']; o['false '+m]=(q*r)[bad].sum()/r0[bad].sum()
    O.append(o)
O=pd.DataFrame(O); O.to_csv(HERE+f'out_sim_{a}.csv'); print('engine growth %.1f, median fall %.1f'%(O.base.mean(),O.fall_base.median()))
for m in L: print(f'{m:22s} growth at equal swing {O[m].mean():+.2f} ({O[m].std()/len(O)**.5:.2f}); median fall {(O["dfall "+m]+O.fall_base).median():.1f}; false-rise loss x{O["false "+m].replace([np.inf,-np.inf],np.nan).median():.2f}')
