"""My own test tools. Day D = UTC day; price = CoinMetrics close at the end of D."""
import numpy as np,pandas as pd
def cm(a):
    d=pd.read_csv(f'/tmp/who2/cm_{a}.csv',parse_dates=['time']); d.index=d['time'].dt.tz_localize(None); assert d.index.max()<pd.Timestamp('2025-07-01'); return d.drop(columns=['asset','time']).astype(float)
def clue(x,lag=1,k=7):  # frozen form; x = coins a day; known at the end of D-lag when used at the close of D
    s=np.log(x.rolling(k).sum()+1); z=(s-s.rolling(365,min_periods=300).mean())/s.rolling(365,min_periods=300).std(); return z.clip(-3,3).shift(lag)
def world(p):
    l=np.log(p); r=l.diff(); s=r.rolling(60).std(); w=pd.DataFrame(index=p.index)
    for n in(5,30,90): w[f'm{n}']=l-l.shift(n)
    w['d200']=l-np.log(p.rolling(200).mean()); w['s60']=s; return w
def fwd(p,h=5):
    l=np.log(p); return (l.shift(-h)-l)/(l.diff().rolling(60).std()*np.sqrt(h))
def rk(a): 
    r=pd.DataFrame(a).rank().values; r=r-r.mean(0); return r/np.maximum(r.std(0),1e-12)
def res(y,X): return y-X@np.linalg.lstsq(X,y,rcond=None)[0] if X is not None else y
def link(x,y,C=None,a='2012',b='2025-06-30',full=False,nshift=400,seed=0,raw=()):
    """partial rank link. raw = control columns used as they are (0/1)."""
    d=pd.concat([x.rename('x'),y.rename('y')]+([C.add_prefix('c_')] if C is not None else []),axis=1).loc[a:b].dropna(); n=len(d)
    R=rk(d[['x','y']].values); X=None
    if C is not None:
        cols=[c for c in d.columns if c.startswith('c_')]; X=rk(d[cols].values); X=np.c_[np.ones(n),X]
    ex=res(R[:,0],X); ey=res(R[:,1],X); ex=ex-ex.mean(); ey=ey-ey.mean(); k=np.sqrt((ex@ex)*(ey@ey)); v=ex@ey/k
    g=np.random.default_rng(seed); sh=g.integers(60,n-60,nshift); S=np.array([np.roll(ex,s)@ey/k for s in sh]); e1=S.std()
    B=np.arange(n)//60; nb=B.max()+1; a_=np.bincount(B,ex*ey); xx=np.bincount(B,ex*ex); yy=np.bincount(B,ey*ey)
    Q=g.integers(0,nb,(1000,nb)); bs=a_[Q].sum(1)/np.sqrt(xx[Q].sum(1)*yy[Q].sum(1)); e2=bs.std(); e=max(e1,e2)
    return (v,e,n,ex,ey,d.index) if full else (v,e,n)
def s(t): return f'{t[0]:+.3f} ({t[1]:.3f}) n {t[2]}'
