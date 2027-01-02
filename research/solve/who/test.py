"""lib + first design. usage: test.py early|late"""
import numpy as np,pandas as pd,sys
from scipy.stats import rankdata
R='/home/user/mint/research/'; DD=pd.date_range('2009-01-03','2025-06-30')
P=pd.read_csv('/tmp/binfo/obm/price.csv',index_col=0,parse_dates=True).PriceUSD[:'2025-06-30']; lp=np.log(P); r1=lp.diff(); sw=r1.rolling(60).std()
def std(x,n=365): return ((x-x.rolling(n,min_periods=int(n*.8)).mean())/x.rolling(n,min_periods=int(n*.8)).std()).clip(-3,3)
def ctl(lp,sw): return pd.DataFrame({'m5':lp.diff(5)/sw,'m30':lp.diff(30)/sw,'m90':lp.diff(90)/sw,'d200':(lp-np.log(np.exp(lp).rolling(200).mean()))/sw,'sw':sw})
def res(y,X): return y-X@np.linalg.lstsq(X,y,rcond=None)[0]
def link(c,y,C,z,ns=400,nb=800,bl=60,lo=60,seed=1):
    """partial rank link; error = larger of time shifts and blocks"""
    d=pd.concat([c.rename('c'),y.rename('y'),C],axis=1)[z].dropna(); K=np.apply_along_axis(rankdata,0,d.values); n=len(d)
    def f(a,y,X): X=np.c_[np.ones(len(a)),X]; a=res(a,X); y=res(y,X); return a@y/np.sqrt(a@a*(y@y))
    v=f(K[:,0],K[:,1],K[:,2:]); g=np.random.default_rng(seed); s=np.std([f(np.roll(K[:,0],k),K[:,1],K[:,2:]) for k in g.integers(lo,n-lo,ns)])
    b=np.std([f(*(lambda q:(q[:,0],q[:,1],q[:,2:]))(K[((g.integers(0,n,n//bl+1)[:,None]+np.arange(bl)).ravel()[:n])%n])) for _ in range(nb)]); return v,max(s,b),n
def fwd(lp,sw,k): return (lp.shift(-k)-lp)/sw/k**.5
def show(n,v): print(f'{n:46s} {v[0]:+.3f} ({v[1]:.3f}) n {v[2]} {"*" if abs(v[0])>2*v[1] else ""}',flush=True)
def brk(lp,L=20): h=lp>lp.rolling(L).max().shift(); return h&~(h.rolling(5).max().shift().fillna(0)>0)
def breaks(c,sign,lp,sw,z,name,cost=5,cut=0.,nr=1000,H=20):
    """c: clue known one day before the break's close or earlier, already shifted. sign: +1 higher is better"""
    b=brk(lp)[z]; d=pd.DataFrame(dict(c=sign*c,y=(lp.shift(-H)-lp)/sw/H**.5,sw=sw)).reindex(b.index[b]).dropna(); g=np.random.default_rng(3); k=lambda a,y:np.corrcoef(rankdata(a),rankdata(y))[0,1]; n=len(d)
    e=np.std([k(d.c.values[j],d.y.values[j]) for j in g.integers(0,n,(2000,n))]); y=(d.y-2*cost*1e-4/(d.sw*H**.5)).values; w=np.where(d.c>cut,1.5,.5); top=np.argsort(-y)[:10]
    def m(w): x=w*y/np.std(w*y); q=y/y.std(); return 100*(1-np.minimum(x,0).sum()/np.minimum(q,0).sum()),100*x[top].sum()/q[top].sum(),x.mean()/1-q.mean()
    o=m(w); Z=np.array([m(g.permutation(w)) for _ in range(nr)])
    print(f'{name}: breaks {n}, false {100*(y<0).mean():.0f}%; link in the expected direction {k(d.c,d.y):+.3f} ({e:.3f}); loss saved {o[0]:.1f}% (random {Z[:,0].mean():.1f} ({Z[:,0].std():.1f})), ten best kept {o[1]:.0f}%, reward change a break {o[2]:+.3f} (random {Z[:,2].mean():+.3f} ({Z[:,2].std():.3f}))')
def blk(D,bl=60,nb=2000,seed=4): g=np.random.default_rng(seed); n=len(D); return np.std([D[((g.integers(0,n,n//bl+1)[:,None]+np.arange(bl)).ravel()[:n])%n].mean() for _ in range(nb)])
def worth(f,which,z,name,costs=(5,10),ppy=365,ns=200):
    """f: size factor per day label D, already lagged so that it was set by the end of D-1 (one full day after the clue)"""
    b=pd.read_csv(R+f'bottle2/base_{which}.csv',index_col=0,parse_dates=True); o=b[z]; x=o.e1-o.tb; F=f.reindex(b.index).ffill(limit=5).fillna(1)
    def one(F,c):
        pos=(o.held*F[z]).clip(upper=1); m=(pos/o.held.replace(0,np.nan)).fillna(1); dt=(pos.diff().abs()-o.held.diff().abs()).fillna(0).clip(lower=0); y=m*x-c*1e-4*dt; return (y*x.std()/y.std()-x).values*ppy*100
    for c in costs: D=one(F,c); print(f'{name} cost {c} bp: {D.mean():+.2f} ({blk(D):.2f}) points a year on the {which} half',end='; ')
    g=np.random.default_rng(5); v=F.values; S=[one(pd.Series(np.roll(v,k),F.index),costs[0]).mean() for k in g.integers(60,len(v)-60,ns)]; print(f'shifted copies {np.mean(S):+.2f} ({np.std(S):.2f})')
Zs={'early':slice('2012','2018'),'late':slice('2019','2025-06-30'),'all':slice('2012','2025-06-30')}
if __name__=='__main__':
    mode=sys.argv[1]; h=np.load('/tmp/who/hist.npz'); ses=dict(small=(0,6),mid=(6,13),large=(13,20))
    V=lambda a,s:np.log(pd.Series(h[a][:,slice(*ses[s]),1].sum(1),DD).rolling(7).sum()+1)
    A=lambda a:np.log(pd.Series(h[a][:,:20,1].sum(1),DD).rolling(7).sum()+1)
    Q={'W1 MAIN deliveries large over small':V('D','large')-V('D','small'),'large deliveries':V('D','large'),'middle deliveries':V('D','mid'),'small deliveries':V('D','small'),'all deliveries':A('D'),'withdrawals large over small':V('W','large')-V('W','small'),'large withdrawals':V('W','large'),'small withdrawals':V('W','small'),'net large':V('W','large')-V('D','large'),'net small':V('W','small')-V('D','small'),'net large less net small':V('W','large')-V('D','large')-V('W','small')+V('D','small'),'new coins spent by miners':np.log(pd.Series(h['M'][:,0],DD).rolling(7).sum()+1)}
    Q={k:std(v).reindex(P.index) for k,v in Q.items()}; S=Q['W1 MAIN deliveries large over small']; C=ctl(lp,sw)
    for nm in([mode] if mode=='early' else ['late','all']):
        z=Zs[nm]; print('##',nm)
        for k,v in Q.items(): show(k+' > 5',link(v.shift(1),fwd(lp,sw,5),C,z))
        for k in(1,20): show(f'main > {k}',link(S.shift(1),fwd(lp,sw,k),C,z))
        show('main, no day of waiting > 5',link(S,fwd(lp,sw,5),C,z)); show('main, nothing held equal > 5',link(S.shift(1),fwd(lp,sw,5),C[[]],z)); show('main with the PAST 5 days',link(S,C.m5,C[[]],z))
        breaks(S.shift(1),-1,lp,sw,z,'W2 '+nm)
        if nm=='early': z=slice('2015-10','2018')
        if nm!='all': worth((1-.5*S).clip(0,2).shift(2),'btc',z,'W3 '+nm)
    if mode=='late': pd.DataFrame(dict(S=S)).loc['2012':].to_csv('w1_daily.csv',float_format='%.4f')
