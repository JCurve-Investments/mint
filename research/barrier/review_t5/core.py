import numpy as np, pandas as pd
from scipy.stats import rankdata
O='/tmp/rt5/obm/'
def obm(m,c='value'):
    d=pd.read_csv(O+m+'.csv',index_col='date',parse_dates=True); d=d[~d.index.duplicated()].asfreq('D'); assert d.index.max()<pd.Timestamp('2025-07-01'); return d[c] if c else d
def price():
    d=pd.read_csv('/tmp/rt5/cm/btc.csv',usecols=['time','PriceUSD'],index_col='time',parse_dates=True); return d.PriceUSD.dropna().asfreq('D').ffill()
def z365(x): return ((x-x.rolling(365,min_periods=365).mean())/x.rolling(365,min_periods=365).std()).clip(-3,3)
def zlog(s,sup,w=7):
    r=s.rolling(w).sum()/sup; return z365(np.log(r.where(r>0)))
def R(x): return rankdata(x,axis=0)
def resid(Y,C):
    X=np.column_stack([np.ones(len(Y)),C]) if C is not None and C.size else np.ones((len(Y),1))
    return Y-X@np.linalg.lstsq(X,Y,rcond=None)[0]
def plink(x,y,C):
    """partial rank link"""
    c=R(C) if C.shape[1] else C
    a=resid(R(x),c); b=resid(R(y),c); return (a@b)/np.sqrt((a@a)*(b@b))
def shiftnull(x,y,C,mn=60,step=1):
    c=R(C) if C.shape[1] else C; rx=R(x); b=resid(R(y),c); n=len(x); out=[]
    X=np.column_stack([np.ones(n),c]); Q=np.linalg.qr(X)[0]
    for s in range(mn,n-mn+1,step):
        a=np.roll(rx,s); a=a-Q@(Q.T@a); out.append(a@b/np.sqrt((a@a)*(b@b)))
    return np.array(out)
def blocks(n,L,rng):
    k=int(np.ceil(n/L)); st=rng.integers(0,n,k); return (st[:,None]+np.arange(L)).ravel()[:n]%n
def bootlink(x,y,C,L=60,B=1000,seed=1):
    rng=np.random.default_rng(seed); return np.array([plink(x[i],y[i],C[i]) for i in (blocks(len(x),L,rng) for _ in range(B))])
def test(x,y,C,a,b,B=1000,step=1,h=5):
    """x already lagged; y forward return from D; window so the result ends at b"""
    d=pd.concat([x.rename('x'),y.rename('y')]+[c.rename(f'c{i}') for i,c in enumerate(C)],axis=1).loc[a:pd.Timestamp(b)-pd.Timedelta(days=h)].dropna()
    X,Y,Z=d.x.values,d.y.values,d.iloc[:,2:].values; l=plink(X,Y,Z); s=shiftnull(X,Y,Z,step=step)
    r=dict(n=len(d),link=l,se_shift=s.std(),t=(l-s.mean())/s.std(),p2=(1+(abs(s)>=abs(l)).sum())/(1+len(s)))
    if B: r['se_block']=bootlink(X,Y,Z,B=B).std()
    return r
def book(W,p,cost=5e-4,fund=1e-4,lag=1):
    """ret[D]= result earned from close D-1 to D; position set at close D-1 with W up to D-1-lag"""
    r=p.pct_change(); lr=np.log(p).diff()
    pos=((W/2).clip(-1,1).rolling(5).mean().shift(lag)*(.4/np.sqrt(365))/lr.rolling(60).std()).clip(-1,1)
    held=pos.shift(1); net=held*r-held.diff().abs().fillna(0)*cost-held.clip(lower=0)*fund
    return pd.DataFrame(dict(held=held,net=net,gross=held*r,r=r))
def sh(x): return x.mean()/x.std()*np.sqrt(365)
def sh_se(x,L=60,B=2000,seed=2):
    x=np.asarray(x);rng=np.random.default_rng(seed); return np.std([ (lambda v:v.mean()/v.std()*np.sqrt(365))(x[blocks(len(x),L,rng)]) for _ in range(B)])
def mdd(x): e=(1+np.asarray(x)).cumprod(); return (1-e/np.maximum.accumulate(np.r_[1,e])[1:]).max()
E1_=('2013-01-01','2018-12-31'); E2_=('2019-01-01','2025-06-30')
