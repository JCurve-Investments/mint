import numpy as np,pandas as pd
from scipy.stats import rankdata
O='/tmp/binfo/obm/'
P=pd.read_csv(O+'price.csv',index_col=0,parse_dates=True);P=P[P.index<'2025-07-01'];lp=np.log(P.PriceUSD);sup=P.SplyCur
def obm(n): x=pd.read_csv(O+n,index_col=0,parse_dates=True).value;return x[x.index<'2025-07-01'].reindex(P.index)
def W(x):
    w=np.log((x.reindex(P.index).rolling(7).sum()/sup).clip(lower=1e-9));return ((w-w.rolling(365).mean())/w.rolling(365).std()).clip(-3,3)
Y=W(obm('spent_value_lt155d_btc.csv'));mom=lp.diff(30)
WIN={'13-18':('2013-01-01','2018-12-31'),'19-25':('2019-01-01','2025-06-30'),'all':('2013-01-01','2025-06-30')}
def ret(h): return lp.shift(-h)-lp
def prep(clues,h,win,ctrl=()):
    """clues: dict of W; returns matrices of ranks; clue lag one day"""
    d=pd.DataFrame({**{k:v.shift(1) for k,v in clues.items()},'m':mom,'y':Y.shift(1),'r':ret(h)})[WIN[win][0]:WIN[win][1]].dropna()
    return d
def resid(y,X):
    X=np.column_stack([np.ones(len(y)),X]);return y-X@np.linalg.lstsq(X,y,rcond=None)[0]
def rk(a): return rankdata(a,axis=0) if a.ndim>1 else rankdata(a)
def stat(C,base,r,pairs):
    """C ranks of clues (n,k); pairs: list (i,[held j])"""
    o=[]
    for i,j in pairs:
        X=np.column_stack([base]+[C[:,q] for q in j]);a=resid(C[:,i],X);b=resid(r,X);o.append(a@b/np.sqrt((a@a)*(b@b)))
    return np.array(o)
def link(d,cols,pairs,comb=None,ns=400,nb=2000,seed=1):
    C=rk(d[cols].values);base=rk(d[['m','y']].values);r=rk(d.r.values);n=len(d);g=np.random.default_rng(seed)
    f=lambda s:np.r_[s,[s@np.array(c) for c in comb]] if comb else s
    est=f(stat(C,base,r,pairs));sh=g.integers(60,n-60,ns);S=np.array([f(stat(np.roll(C,k,0),base,r,pairs)) for k in sh])
    Bk=[];
    for _ in range(nb//4):
        ix=((g.integers(0,n,n//60+1)[:,None]+np.arange(60))%n).ravel()[:n];Bk.append(f(stat(C[ix],base[ix],r[ix],pairs)))
    return est,S.std(0),np.array(Bk).std(0),n
