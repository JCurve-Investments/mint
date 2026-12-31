"""BET without its floor: worlds with single days shuffled (no memory inside blocks), and real markets. After the exam, explains only."""
import sys; sys.argv=['x']; from markets import *; import warnings; warnings.filterwarnings('ignore'); T=pd.Timestamp
import worlds as w
g=np.random.default_rng(77); N=1000; idx=g.integers(0,len(w.Z0),(N,w.n))
for lab,ix in(('60-day blocks',w.draw(601)[:N]),('single days',idx)):
    for kind in('stays','dies 3','reverses 3','no edge'):
        e=w.Z0[ix]+w.ratios(kind)*w.sd/365; F=e[:,:,0]+w.IR; o=[]
        for i in range(N): R,k,low=bet(np.c_[F[i],np.full(w.n,w.IR)],fl=0.); x=R-w.IR; o.append((x.mean()*365,x.std(),(F[i]-w.IR).mean()*365,(F[i]-w.IR).std(),low))
        o=np.array(o); u=o[:,3].mean()/o[:,1].mean(); d=100*(u*o[:,0]-o[:,2]); print(lab,kind,'BET no floor, equal swing %+.2f (%.2f), lowest %.2f'%(d.mean(),d.std()/N**.5,o[:,4].min()))
par={m:i%2 for D in(Y,C) for i,m in enumerate(sorted(D))}
def go(S,a,b,ppy,bl,lab,per,rem):
    R={}
    for m,x in S.items():
        X=np.maximum(np.nan_to_num(x[['F','C','H','S','O']].values),-.95); r,k,l=bet(X,fl=0.); R[m]=(x.index,X,{'BET no floor':(r,None,k,l)})
    show(score(R,lambda m: rem is None or par[m]==rem,T(a),T(b),ppy,bl),lab,per)
go({'b':B},'2006','2025-07-01',365,'Y','Bitcoin half',1,None); go({'b':G},'2006','2025-07-01',252,'Y','gold half',1,None); go(Y,'1900','2010',252,'Y','Yahoo first',1,0); go(Y,'2010','2025-07-01',252,'Y','Yahoo late',1,1); go(C,'1900','2023',365,'2Q','coins first',2,0); go(C,'2023','2025-07-01',365,'2Q','coins late',2,1)
