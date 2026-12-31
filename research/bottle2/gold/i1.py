import sys; sys.path.insert(0,'/home/user/mint/research/bottle2/gold')
from load import *
from scipy.stats import rankdata
part=sys.argv[1]; R=np.random.default_rng(1)
h=hold(); g=px('GLD'); c=g.close; r=np.log(c).diff()
sh=(h.oz/h.ozps); f=np.log(sh[sh.notna()]).diff().clip(-.05,.05).reindex(c.index).fillna(0.)
def resid(H,fl=f,W=int(sys.argv[2]) if len(sys.argv)>2 else 500):
    F=fl.rolling(H).sum(); X=pd.DataFrame(dict(k=1.,a=r.rolling(H).sum(),b=r.rolling(20).sum().shift(H),c=r.rolling(60).sum().shift(H),d=r)); ok=X.notna().all(axis=1)&F.notna()
    x=X[ok].values;y=F[ok].values; A=np.cumsum(np.einsum('ij,ik->ijk',x,x),0);B=np.cumsum(x*y[:,None],0); e=np.full(len(y),np.nan)
    for i in range(250+H,len(y)): e[i]=y[i]-x[i]@np.linalg.solve(A[i-H]-(A[i-H-W] if i-H>=W else 0)+1e-9*np.eye(5),B[i-H]-(B[i-H-W] if i-H>=W else 0))
    e=pd.Series(e,index=X.index[ok]).reindex(c.index); return e/e.rolling(250,min_periods=60).std()
rc=lambda a,b: np.corrcoef(rankdata(a),rankdata(b))[0,1]
def boot(fn,D,H,n=1000):
    b=(D.index.year*12+D.index.month)//(3 if H>5 else 1); u=np.unique(b); ix=[np.flatnonzero(b==k) for k in u]; o=[]
    for _ in range(n): j=np.concatenate([ix[k] for k in R.integers(0,len(u),len(u))]); o.append(fn(D.iloc[j]))
    return np.nanstd(o)
def fwd(s,H,lag): return np.log(s).shift(-H-lag)-np.log(s).shift(-lag)
sel=lambda D: D[(D.index>='2005-01-01')&(D.index<'2016-01-01')] if part=='dev' else D[D.index>=('2016-01-01' if part=='exam' else '2024-01-01')]
def link(u,s,H,lag=1): D=sel(pd.DataFrame(dict(u=u,y=fwd(s,H,lag))).dropna()); fn=lambda d:rc(d.u,d.y); return f'{fn(D):+.3f} ({boot(fn,D,H):.3f}) n={len(D)}'
if __name__=='__main__':
    U={H:resid(H) for H in(5,10,20,40,60)}
    for H in(5,20): print('MAIN u%d next %d'%(H,H),link(U[H],c,H),'| extra day',link(U[H],c,H,2),'| acting same evening, impossible',link(U[H],c,H,0))
    for w in(5,10,20,40,60): print(' neighbours window',w,'next5',link(U[w],c,5),'next20',link(U[w],c,20))
    for H in(5,20): print(' raw flow',H,link(f.rolling(H).sum(),c,H))
    print(' momentum 20 itself',link(r.rolling(20).sum(),c,20))
    for s in('SLV','GDX'): 
        z=px(s).close.reindex(c.index); print(' on',s,[link(U[H],z,H) for H in(5,20)])
    P=r.rolling(20).sum()
    for nm,base,cond in(('absorbed',P<=0,U[20]>.5),('covering',P>0,U[20]<-.5)):
        D=sel(pd.DataFrame(dict(b=base,c=cond,y=fwd(c,20,1),u=U[20])).dropna()); D=D[D.b]; fn=lambda d:100*(d.y[d.c].mean()-d.y[~d.c].mean()); print(' mix',nm,f'share {D.c.mean():.2f}: {fn(D):+.2f}% ({boot(fn,D,20):.2f}) per 20d')
    # planted
    q=[]
    for H,t in((5,.10),(20,.10),(20,.20)):
        k=0
        for s in range(40):
            D=sel(pd.DataFrame(dict(u=U[H],y=fwd(c,H,1))).dropna()); L=int(R.integers(250,len(D)-250)); y=np.roll(D.y.values,L); y=y+t*y.std()*np.clip(D.u.values,-3,3); d=D.assign(y=y); fn=lambda d:rc(d.u,d.y); k+=fn(d)>2*boot(fn,d,H,60)
        q.append((H,t,k/40))
    print(' planted link found',q)
