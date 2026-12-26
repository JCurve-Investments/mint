import sys;sys.dont_write_bytecode=True
import numpy as np,pandas as pd,json,re,warnings;warnings.filterwarnings('ignore')
from scipy import stats as st
R='/home/user/w/run/r3/reopened/';O='/home/user/w/r/research/grand3/reopened/out/';END=pd.Timestamp('2025-07-01');DAY=pd.Timedelta(days=1)
A,Z='2022-01-01','2025-06-30'
t=pd.read_csv('/home/user/w/data/p226/t3/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0];t=pd.to_numeric(t,errors='coerce').dropna();t=t[t.index<END]
TB=(t/36500).reindex(pd.date_range('2017-01-01',Z)).ffill()
M=pd.read_csv('/home/user/w/r/research/grand2/challenger/out/daily.csv',index_col=0,parse_dates=True)['MINT']
def bix(n,L,B=4000,seed=5):
    g=np.random.default_rng(seed);k=int(np.ceil(n/L));s=g.integers(0,n,(B,k));return ((s[:,:,None]+np.arange(L))%n).reshape(B,-1)[:,:n]
def bs(X,f,L=91,B=4000,seed=5):
    """X: arrays (k,n); f of the k means; circular blocks of L days"""
    X=np.atleast_2d(np.asarray(X,float));n=X.shape[1];C=np.c_[np.zeros(len(X)),np.cumsum(np.c_[X,X],1)];g=np.random.default_rng(seed);k=n//L;s=g.integers(0,n,(B,k));S=(C[:,s+L]-C[:,s]).sum(2)/(k*L);v=float(f(X.mean(1)));e=float(np.std(f(S)))*np.sqrt(k*L/n);return v,e,float(st.norm.sf(v/e)) if e>0 else np.nan
def mean(x,L=91): v,e,p=bs([x],lambda s:s[0]*36500,L);return dict(pts=round(v,2),se=round(e,2),p=round(p,4))
def sr(x,L=91):
    x=np.asarray(x,float);v,e,p=bs([x,x*x],lambda s:s[0]/np.sqrt(np.maximum(s[1]-s[0]**2,1e-18))*365**.5,L);return dict(sr=round(v,2),se=round(e,2),p=round(p,4))
def fall(r): e=(1+r).cumprod();return round(100*float((e/np.maximum.accumulate(np.maximum(e,1))-1).min()),2)
def overlay(x,share=.2,half=1.,a=A,z=Z,shift=0.):
    """MINT plus a book of excess returns x, sized from past days to `share` of MINT's swing (old rule res.stream), both at MINT's own swing. half: share of the book's average gain kept"""
    m=M[x.index[0]:z];tb=TB[m.index];s=x.reindex(m.index).fillna(0);v=np.maximum(s.rolling(180,min_periods=60).std(),s.expanding(60).std()).shift(2);vm=m.rolling(365,min_periods=60).std().shift(2);w=(share*vm/v).clip(upper=2).fillna(0)[a:]
    m=m[a:];tb=tb[a:];d=(w*s[a:]);d=d*min(1,share/(d.std()/m.std()));d=d-(1-half)*d.mean();e=(m-tb);c=e+d
    v,se,p=bs([e,e*e,c,c*c],lambda q:36500*(q[2]*np.sqrt((q[1]-q[0]**2)/(q[3]-q[2]**2))-q[0]));k=e.std()/c.std();n=tb+k*c
    return dict(gain=round(v,2),se=round(se,2),p=round(p,4),link=round(float(np.corrcoef(d,e)[0,1]),2),units=round(float(w.mean()),2),fall_mint=fall(m),fall_new=fall(n)),n
