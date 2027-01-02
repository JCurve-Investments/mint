import importlib,sys; sys.argv=['x','exam']; from test import *
E=pd.concat({k:pd.read_csv(f'/home/user/mint/research/bottle2/base_{k}.csv',parse_dates=[0],index_col=0) for k in('btc','gold')},axis=1); print(E.columns.tolist()[:12],E.index[[0,-1]])
b=E[('btc','e1')].fillna(0); G=E[('gold','e1')].fillna(0); tb=E[('btc','tb')].ffill(); MN=(b+G)/2
R=np.exp(np.log(p).diff())-1; sw=np.log(p).diff().rolling(60).std()
def book(w,c):  # position known at end of D-1 (w already lagged a day) earns day D's move
    q=((w/2).clip(-1,1).rolling(5).mean()*.4/365**.5/sw).clip(-1,1).shift(0); q=q.fillna(0); return q.shift(0)*R.shift(0)*0+q.shift(0)*R-c*q.diff().abs()-.0001*q.abs(),q
def eq(B,x,sh=.25,per=365):
    x=x.reindex(B.index).fillna(0); e=B-T_(B); s=sh*e.std()/x.std()*x+e; return s*e.std()/s.std()
def T_(B): return tb.reindex(B.index).fillna(0)
def mdd(e): w=(1+e).cumprod(); return 100*(1-w/w.cummax()).max()
rng=np.random.default_rng(3)
def gain(B,x,a,z):
    B=B[a:z]; n=eq(B,x); e=B-T_(B); d=((n-e)*365*100).values; k=60; m=len(d)//k; bl=d[:m*k].reshape(m,k).mean(1); se=np.std([bl[rng.integers(0,m,m)].mean() for _ in range(2000)]); lam=1
    f0=mdd(e); lo,hi=.2,3.
    for _ in range(40):
        mid=(lo+hi)/2; lo,hi=(mid,hi) if mdd(n*mid)<f0 else (lo,mid)
    return d.mean(),se,f0,mdd(n),(n*lo).mean()*36500-e.mean()*36500
for nm,w in(('S (C4)',S),('H',H),('REST',Rr:=W(g('rest'))),('total T5',T)):
    for c in(.0005,.001):
        x,q=book(w,c)
        for a,z in(('2015-10','2018-12'),('2019','2025-06-30')):
            y=x[a:z]; k=60; m=len(y)//k; bl=y.values[:m*k].reshape(m,k); sh=lambda v:v.mean()/v.std()*365**.5; ss=np.std([sh(bl[rng.integers(0,m,m)].ravel()) for _ in range(1000)])
            print(f'{nm:9s} cost {c*1e4:.0f} {a[:4]} Sharpe {sh(y):+.2f} ({ss:.2f})',' '.join(f'{n}: {v[0]:+.2f} ({v[1]:.2f}) fall {v[2]:.1f}>{v[3]:.1f} equal fall {v[4]:+.1f}' for n,v in(('btc half',gain(b,x,a,z)),('MINT',gain(MN,x,a,z)))))
