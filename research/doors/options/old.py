import sys; sys.path.insert(0,'/home/user/mint/research/doors/options'); sys.dont_write_bytecode=True
from pack import *
def bt(x,f,B=63,n=4000):
    g=np.random.default_rng(3); T=len(x); s=g.integers(0,T,(n,T//B+1)); i=((s[:,:,None]+np.arange(B)).reshape(n,-1)[:,:T])%T; return f(x[i]).std()
def o1(a,b,s,e,mult):
    Y={};raw={}
    for m in('spy','qqq','iwm'):
        if m=='qqq' and a<2011: aa=2011
        else: aa=a
        R=real(m,'x',30,aa,b,mult,legs=[(-.5,0,-1),(-2.,0,1)]); y=(R.o/R.wd.shift(1).clip(lower=.01))[s:e].fillna(0); y=y.where(R.wd.shift(1)[s:e]>.01,0); X=np.c_[np.ones(len(y)),R.ex.reindex(y.index),R.ex.shift(1).reindex(y.index).fillna(0)]
        if m=='qqq' and a<2011: k=y.index>='2011-06'; y=y[k]; X=X[k]
        be=np.linalg.lstsq(X,y.values,rcond=None)[0]; Y[m]=y-X[:,1:]@be[1:]; raw[m]=y
        print(f'   {m} x{mult:.0f} {s}-{e}: raw reward {SR(y):.2f}, share-free {SR(Y[m]):.2f}, beta {be[1:].round(2)}, yearly {25200*y.mean():.1f}% on money at risk, mar20 {100*y["2020-02-20":"2020-03-23"].sum():.0f}%')
    D=pd.DataFrame({m:v/v.std() for m,v in Y.items()}); p=D.mean(axis=1); D2=pd.DataFrame({m:v/v.std() for m,v in raw.items()}).mean(axis=1); f=lambda z:z.mean(-1)/z.std(-1)*252**.5; print(f'O1 pooled {s}-{e} x{mult:.0f}: share-free {f(p.values):.2f} ({bt(p.values,f):.2f}); raw {f(D2.values):.2f} ({bt(D2.values,f):.2f})',flush=True)
for a,b,s,e in((2008,2016,'2008-04','2016-12'),(2016,2025,'2017-01','2025-06')): [o1(a,b,s,e,k) for k in(1.,2.)]
# O2
W=[];Al=[]
for m in('spy','qqq','iwm'):
    R=pd.read_pickle(f'/tmp/opt/r_{m}.pkl'); S,r=under(m); v=(r**2).ewm(halflife=20).mean()**.5*252**.5; q=(R.atm/v.reindex(R.index)); rich=(q>q.expanding(252).median()).shift(1).fillna(False) & (pd.Series(np.arange(len(q)),q.index)>252); k=2*252/21; W.append((R.A*k).where(rich,0).rename(m)); Al.append((R.A*k).rename(m))
W=pd.concat(W,axis=1);Al=pd.concat(Al,axis=1)
for s,e in(('2009','2016'),('2017','2025')):
    x=W[s:e].mean(axis=1).fillna(0); z=(Al-W)[s:e].mean(axis=1).fillna(0); f=lambda y:y.mean(-1); print(f'O2 {s}-{e}: dear days {x.mean():+.2f} ({bt(x.values,f):.2f}), other days {z.mean():+.2f} ({bt(z.values,f):.2f}) points a year at a 2% cap; share of days {100*(W[s:e]!=0).mean().mean():.0f}%')
# O3
for m in('spy','qqq','iwm'):
    R=pd.read_pickle(f'/tmp/opt/r_{m}.pkl'); q=(R.atm/R.V); print('O3',m,'volatility at the price / index, median by period',q[:'2016'].median().round(3),q['2017':].median().round(3),'80% of days',q['2017':].quantile([.1,.9]).round(2).tolist())
for t in('early','late'):
    O=pd.read_pickle(f'/tmp/optfull/cells_{t}.pkl'); print(t,'half spread in points, 30 days:',O[O.L==30].groupby(['mkt','cell']).hs.median().unstack(1).round(2).to_string())
    z=O[(O.L==7)&(O.cell=='C2')].copy(); z['m']=-(z.sell*vega(z.F,z.K,z.iv,z.n/365)/100/z.F); z['pts']=-z.m/z.sess*252*100; print('   7-day call +2 sold: points a year per full share value',z.groupby('mkt').pts.mean().round(2).to_dict(),'median price',z.groupby('mkt').bid.median().round(2).to_dict(),'worst single % of share',(100*-z.m).groupby(z.mkt).min().round(1).to_dict(),'bid median share of days under 5 cents',(z.bid<.05).mean().round(2)); d=z.groupby(['date','mkt']).pts.mean().unstack().mean(axis=1); print('   pooled %.2f (%.2f); weekly-sum reward about %.2f'%(d.mean(),bt(d.values,lambda y:y.mean(-1)),d.rolling(5).mean().mean()/(d.rolling(5).mean().std()*52**.5/52)/52*1)); z['s2']=z.sell2; print('   double spread points',z.groupby('mkt').s2.mean().round(2).to_dict()); print('   by year',z.groupby(z.date.dt.year).sell.mean().round(2).to_dict())
