"""Test 2. Joint ten-year histories: MINT (six/years World, disasters on) beside the share engine in real ten-year stretches. Simulation only."""
import sys,os; sys.dont_write_bytecode=True
HERE='/home/user/mint/research/barrier/third/'; Y='/home/user/mint/research/six/years/'
import numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
sys.path.insert(0,HERE); from data import table; from t1 import engines
sys.path.insert(0,Y); os.chdir(Y); from sim import *
N=8000; T=.04; D=3650
def bears(s):
    """peak to low of every fall of 20% or more, ended by a rise of 20% from the low"""
    v=s.values; b=np.zeros(len(v),bool); hi=0; lo=0; down=False
    for i in range(len(v)):
        if not down:
            if v[i]>=v[hi]: hi=i
            elif v[i]<=.8*v[hi]: down=True; lo=i
        else:
            if v[i]<v[lo]: lo=i
            elif v[i]>=1.2*v[lo]: b[hi+1:lo+1]=True; down=False; hi=i
    return pd.Series(b,s.index)
t=table(); B=bears(t.S)
def cal(x,how): I=pd.date_range('1928-04-01','2025-06-30'); return (x.reindex(I).fillna(0.) if how=='r' else x.reindex(I).ffill().fillna(False).astype(bool)).values
def share(form='F1',seed=11):
    f=cal(engines(t)[form],'r'); b=cal(B,'f'); g=np.random.default_rng(seed); i=(g.integers(0,len(f),N)[:,None]+np.arange(D))%len(f); sw=pd.Series(f,pd.date_range('1928-04-01','2025-06-30')).resample('ME').sum().std()*12**.5
    return dict(f=f-f.mean(),b=b,i=i,sw=sw,sd=f.std(),u=g.standard_normal(N))
class MINT:
    def __init__(s,both,halves=(.5,.5)):
        X=load(); W=World(X,N=N,seed=1); W.c=calib(X,both=both); s.X=X; a,b=halves
        s.E=(W.run(wb=a,wg=b,T=T,full=True)-T/365).astype(np.float32); s.lb=(a*W.level('btc')/365).astype(np.float32); s.mu=s.E.mean(); k=a*X.g_btc+b*X.g_gold; s.sd=k.std()
def join(M,S,R,bear=.45,calm=.15,zero=True,ontop=False):
    """MINT with its links to shares, and the share engine with reward R"""
    z=S['f']/S['sd']; rho=np.where(S['b'],bear,calm); add=rho*z*M.sd; add=(add-(0 if ontop else add.mean())).astype(np.float32); c=np.sqrt(1-rho**2).astype(np.float32); i=S['i']
    E=(M.E-M.mu)*c[i]+M.mu+add[i]
    if zero: b=S['b']; E-=M.lb[:,None]*((b-(0 if ontop else b.mean())).astype(np.float32))[i]
    F=(S['f']).astype(np.float32)[i]+((R+.15*S['u'])*S['sw']/365).astype(np.float32)[:,None]
    return E,F
med=lambda r:np.median(np.exp(np.log1p(r).sum(1,dtype=np.float64)/10)-1)
def meas(r):
    w=np.cumprod(1+r,1,dtype=np.float64); Yr=w[:,364::365]; y=Yr/np.c_[np.ones(len(Yr)),Yr[:,:-1]]-1; f=(1-w/np.maximum(np.maximum.accumulate(w,1),1)).max(1); return dict(ret=100*med(r),fall=100*np.median(f),fall20=100*np.quantile(f,.95),lose=100*(y<0).mean())
def solve(E,F,s,target):
    lo,hi=0.,1.2; q=lambda m:med(T/365+m*E+s*F)
    if q(lo)>target: return None
    for _ in range(11):
        m=(lo+hi)/2; lo,hi=(m,hi) if q(m)<target else (lo,m)
    return (lo+hi)/2
def size(Sm,R,link=.2,sm=.127,ss=.107): a,b=Sm-link*R,R-link*Sm; return max(b/a,0)*sm/ss
