"""Low funding rule: data, rule, theory, coin panel. Funding cut at 30 June 2025. Units: percent a year; costs in percent of the pair."""
import os,json,numpy as np,pandas as pd
from numba import njit
RAW='/tmp/e8/raw'; END=pd.Timestamp('2025-07-01'); OUT='/home/user/mint/research/refine/final/out/'; B=.7; COST=dict(low=.12,ten=.17,forty=.47); NS=(3,7,14,30,60); HS=(0,1,2,3,5,8)
def bill():
    d=pd.read_csv('/tmp/ext/dtb3.csv',index_col=0,parse_dates=True); d=d[d.index<END]; s=pd.to_numeric(d.iloc[:,0],errors='coerce').dropna(); g=pd.date_range('2019-12-01','2025-06-30'); s=s.reindex(s.index.union(g)).ffill().shift(0).reindex(g); assert s.index.max()<END; return s
def panel(k=30,btc=False):
    d=pd.read_parquet(RAW+'/income/funding.parquet'); d=d[d.t<END.value//10**9] if END.value>1e15 else d[d.t<1751328000]; d['day']=pd.to_datetime(d.t,unit='s').dt.normalize(); assert d.day.max()<END
    if btc: d=d[d.s=='BTCUSDT']
    else: first=d[d.s!='BTCUSDT'].groupby('s').t.min().sort_values(kind='stable'); d=d[d.s.isin(first.index[:k])]
    f=d.groupby(['day','s']).f.sum().unstack()*36500; f=f.reindex(pd.date_range('2020-01-01','2025-06-30'))
    for c in f: a,b=f[c].first_valid_index(),f[c].last_valid_index(); f.loc[a:b,c]=f.loc[a:b,c].fillna(0.)
    return f
@njit(cache=True)
def _st(m,lo,hi):
    o=np.ones(len(m)); on=1.
    for i in range(len(m)):
        if m[i]==m[i]: on=0. if m[i]<lo[i] else (1. if m[i]>hi[i] else on)
        o[i]=on
    return o
def rule(f,T,N,h,b=B):
    """f: daily funding (% a year) of complete days; decided at 00:00 from the N days before; 1 = pair on"""
    m=f.rolling(N).mean().shift(1); t=T.reindex(f.index).shift(1).bfill()+b; return pd.Series(_st(m.values,(t-h).values,(t+h).values),f.index)
def gain(f,T,on,c,b=B):
    """rule minus always on, % of the pair by day: the pair's lack or excess over T-bills while off, less switches"""
    t=T.reindex(f.index); return -(1-on)*(f-t-b)/365-np.abs(on.diff().fillna(0))*c
def cb(n,B_=2000,L=91,seed=11): g=np.random.default_rng(seed); return ((g.integers(0,n,(B_,n//L+1))[...,None]+np.arange(L))%n).reshape(B_,-1)[:,:n]
def dp(phi,mu,sd,c,b=B,n=601,span=8.):
    """best thresholds for a level that follows x'=mu+phi(x-mu)+sd e (daily, % a year), costs c each way; average reward, value iteration"""
    s=sd/np.sqrt(1-phi**2); x=np.linspace(mu-span*s,mu+span*s,n); from math import erf
    cdf=lambda z:.5*(1+np.vectorize(erf)(z/2**.5)); e=np.r_[-np.inf,(x[1:]+x[:-1])/2,np.inf]; m=mu+phi*(x-mu); P=np.diff(cdf((e[None,:]-m[:,None])/sd),axis=1); D=np.zeros(n)                # D = V_on - V_off just before the choice
    for _ in range(60000):
        Dn=np.clip(x/365+P@D,-c,c)
        if np.abs(Dn-D).max()<1e-9: break
        D=Dn
    q=x/365+P@D; return float(x[np.argmax(q>-c)]),float(x[np.argmax(q>=c)])                    # leave below the first, return above the second (x = f - T - b)
@njit(cache=True)
def _sum(x,K):
    o=np.ones(len(x)); on=1.; s=0.; e=0.
    for i in range(len(x)):
        o[i]=on                                  # held during day i, known before it
        if x[i]==x[i]:
            s+=x[i]; e=max(e,s) if on else min(e,s)
            if on and s<e-K: on=0.; e=s
            elif not on and s>e+K: on=1.; e=s
    return o
def rule2(f,T,K,b=B): return pd.Series(_sum(((f-T.reindex(f.index)-b)/365).values,K),f.index)
def panel2():
    d=pd.read_parquet(RAW+'/income/funding.parquet',columns=['s','t']); d=d[(d.t<1751328000)&(d.s!='BTCUSDT')]; o=d.groupby('s').t.min().sort_values(kind='stable').index; f=panel(60); return f[[c for c in f if c in set(o[30:60])]]
