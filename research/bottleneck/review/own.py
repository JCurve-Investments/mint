import numpy as np,pandas as pd,sys
from scipy.signal import lfilter
from scipy.stats import rankdata
R='/tmp/e8/raw/';K0=(21,63,126,252)
OLD=dict(CLF=1,HOF=0,NGF=1,**{'6EF':1,'6JF':1,'6BF':1,'6AF':1},ZNF=1,ZBF=1,ESF=1,NQF=1,GSPC=1,N225=1,FTSE=0,GDAXI=0,HSI=0,AXJO=0,SIF=0,HGF=0,ZCF=0,ZSF=0,ZWF=0,KCF=0,SBF=0,CTF=0,LEF=0)
def vol(r,h=20):  # adjusted ewm of r^2
    a=.5**(1/h);r2=r*r;return np.sqrt(lfilter([1],[1,-a],r2)/lfilter([1],[1,-a],np.ones(len(r))))
def lag(l,k):
    o=np.full(len(l),np.nan);o[k:]=l[:len(l)-k] if k else l;return o
def clue(l,K=K0,parts=False,med=True):
    r=np.diff(l);v=np.r_[np.nan,vol(r)];v[:60]=np.nan
    f=[(np.tanh((l-lag(l,k-5))/(v*k**.5))-np.tanh((l-lag(l,k))/(v*k**.5))) for k in K]
    m=pd.Series(v).rolling(250,min_periods=120).median().values if med else 1
    return (np.array(f)*(m/v) if parts else sum(f)/len(K)*m/v),v
def out(l,v,skip=1,h=5):
    n=len(l);y=np.full(n,np.nan);y[:n-skip-h]=l[skip+h:]-l[skip:n-h];return y/v
def load(which):
    P={}
    if which=='f':
        for s,c in OLD.items():
            a=pd.read_csv(R+f'b1/{s}.csv',index_col=0,parse_dates=True);a=a[~a.index.duplicated(keep='last')].close;a=a[a>0];assert a.index.max()<pd.Timestamp('2025-07-01')
            P[s]=(np.log(a.values),a.index,(a.index<'2007-01-01') if c else np.ones(len(a),bool))
    elif which=='e':
        Q=pd.read_csv(R+'etf22.csv',index_col=0,parse_dates=True)
        for s in Q: c=Q[s].dropna();P[s]=(np.log(c.values),c.index,np.ones(len(c),bool))
    else:
        s=pd.read_csv('/tmp/e8/review3/btc.csv',index_col=0,parse_dates=True).iloc[:,0];P['B']=(np.log(s.values),s.index,s.index>='2017-09-01')
    return P
def pr(x,y):
    a=rankdata(x);b=rankdata(y);n=len(a);return a/n-.5,b/n-.5
def pool(P,K=K0,skip=1,flip=None,ret=False,cap=15,sel=None):
    X,Y,T,M=[],[],[],[]
    for s,(l,t,k) in P.items():
        if flip is not None:
            r=np.diff(l);m=r.mean();l=np.r_[0,np.cumsum((r-m)*flip[t.values[1:].astype('datetime64[D]').astype(int)]+m)]
        x,v=clue(l,K);y=out(l,v,skip);k=k&np.isfinite(x)&np.isfinite(y)&(np.abs(y)<cap)
        if sel is not None:k=k&sel(t)
        if k.sum()<60:continue
        a,b=pr(x[k],y[k]);X.append(a);Y.append(b);T.append(t.values[k]);M+=[s]*k.sum()
    x,y=np.concatenate(X),np.concatenate(Y);rho=(x*y).mean()/np.sqrt((x*x).mean()*(y*y).mean())
    return (rho,x*y*12,np.concatenate(T),np.array(M)) if ret else rho
def boot(z,t,f,B=5000,L=1):
    g=pd.Series(z).groupby(pd.PeriodIndex(pd.DatetimeIndex(t),freq=f)).agg(['sum','count']).sort_index().values;r=np.random.default_rng(1);i=r.integers(0,len(g),(B,len(g)));q=g[i].sum(1);m=q[:,0]/q[:,1];o=g[:,0].sum()/g[:,1].sum();return round(o,4),round(m.std(),4),round(float((m-m.mean()>=o).mean()),4)
