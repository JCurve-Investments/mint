"""H1: does the pool's past reward foretell its next quarter?"""
from cent import *
def qx(r,K=36,h=3):
    r=np.asarray(r); c=np.r_[0,np.cumsum(r)]; t=np.arange(K,len(r)-h+1,h); return c[t]-c[t-K],c[t+h]-c[t],t
def link(r,**k): X,Y,_=qx(r,**k); return np.corrcoef(X,Y)[0,1]
def shuf(r,n=5000,seed=1,**k):
    g=np.random.default_rng(seed); r=np.asarray(r); m=len(r)//12; B=r[len(r)-12*m:].reshape(m,12); return np.array([link(B[g.permutation(m)].ravel(),**k) for _ in range(n)])
def test(r,lab,**k):
    z=shuf(r,**k); l=link(r,**k); p=2*min((z>=l).mean(),(z<=l).mean()); print(f'{lab:34s} months {len(r)} link {l:+.3f}, chance {z.mean():+.3f} error {z.std():.3f}, above chance {l-z.mean():+.3f}, p two-sided {p:.3f}',flush=True); return l-z.mean(),z.std(),p
def size(r,K=36): c=np.r_[0,np.cumsum(r)]; t=np.arange(K,len(r)+1); return np.clip((2+(c[t]-c[t-K]))/7/.5,0,2)         # known at the end of month t-1, used for month t
SR=lambda x:x.mean()/x.std()*12**.5
def learn(r,ret,lab):
    """r pool (monthly, period index), ret stream to size"""
    w=pd.Series(size(r.values),r.index[35:]+1); w=w[w.index<=r.index[-1]]; j=w.index.intersection(ret.index); a=(w[j]*ret[j]); b=ret[j]; d=(a/a.std()-b/b.std())/12**.5*10*12; y=d.groupby(d.index.year//1).mean(); n=len(y); print(f'{lab:34s} learner gain {10*(SR(a)-SR(b)):+.2f} (error {d.groupby(np.arange(n).repeat(1)[pd.factorize(d.index.year)[0]]).sum().std()*n**.5/len(d):.2f}) points at 10% swing; twin {SR(b):.2f}; mean size {w[j].mean():.2f} spread {w[j].std():.2f}'); return w
if __name__=='__main__':
    X=returns(); x,pos=reward(X); P,G=pool(x); P=P[P[P.isna()].index[-1]+1:] if P.isna().any() else P; print('unbroken run starts',P.index[0]); assert P.index.is_monotonic_increasing and len(P)==(P.index[-1]-P.index[0]).n+1,(P.index[0],len(P)); print('pool from',P.index[0])
    E,L=P[:'1984-12'],P['1985-01':]
    R=test(E,'EXAM to 1984'); test(E,' next 12 months',h=12); test(L,'1985 on (read before)'); test(P,'all'); learn(E,E,'pool, exam'); learn(P,P['1985-01':],'pool, 1985 on')
    print('reward of the pool by 20 years',{f'{a}-{a+19}':round(SR(P[str(a):str(a+19)]),2) for a in range(P.index[0].year//20*20,2025,20)}); print('exam',round(SR(E),2),'1985 on',round(SR(L),2),'2009 on',round(SR(P['2009':]),2))
    for g in G: v=G[g].dropna(); v=v[v.index>=v.index[-1]-len(v)+1]; u=v[:'1984-12']; print(g,v.index[0],{f'{a}':round(SR(v[str(a):str(a+19)]),2) for a in range(v.index[0].year//20*20,2025,20)}); len(u)>240 and test(u,g+' to 1984')
    for k in(12,60,120): test(E,f'other window {k}',K=k)
    for f,n in(('gold','gold'),('btc','btc')):
        b=pd.read_csv(f'/home/user/mint/research/bottle2/base_{f}.csv',index_col=0,parse_dates=True)[:'2025-06-30']; m=(b.e1-b.tb).groupby(b.index.to_period('M')).sum(); m=m['2006-01' if f=='gold' else '2015-10':]; learn(P,m,'MINT '+n)
    P.to_frame('pool').join(G).to_csv('out_pool_monthly.csv',float_format='%.4f'); x.to_pickle('/tmp/panel_x.pkl')
