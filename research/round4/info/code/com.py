"""Shared pieces of ROUND4 info: hourly panel, cluster errors, shuffled clues, Holm. All data end 30 June 2025."""
import json,os,sys,numpy as np,pandas as pd
sys.dont_write_bytecode=True
D='/tmp/e8/raw/r4_info/';RUN='/tmp/run/r4_info/';OUT='/home/user/mint/research/round4/info/out/';END=1751328000//3600
OLD=['BTC','ETH','SOL','XRP','DOGE','ADA','LTC','LINK','BCH','AVAX','DOT','BNB']
base=lambda s:s[:-4].replace('1000','')
UNI=json.load(open(RUN+'uni.json'))
def panel(ss):
    """wide hourly arrays: open, high, low, close, dollars, taker-buy dollars; row = hour since 1970, label = START of the hour"""
    X={s:pd.read_parquet(D+f'k1h/{s}.parquet').set_index('t') for s in ss if os.path.exists(D+f'k1h/{s}.parquet')}
    lo=min(x.index.min() for x in X.values());ix=np.arange(lo,END);W={}
    for k in('o','h','l','c','qv','tb'): W[k]=pd.DataFrame({s:x[k].reindex(ix) for s,x in X.items()},index=ix)
    dead=(W['qv'].fillna(0)==0);assert ix.max()<END
    for k in('o','h','l','c'): W[k]=W[k].mask(dead)
    return W
def cl(X,y,g):
    """least squares with errors by cluster; returns coefficient, error, t for every column (constant added last)"""
    X=np.c_[X,np.ones(len(X))];ok=np.isfinite(X).all(1)&np.isfinite(y);X,y,g=X[ok],y[ok],np.asarray(g)[ok];A=np.linalg.pinv(X.T@X);b=A@X.T@y;u=X*(y-X@b)[:,None]
    c=pd.factorize(g)[0];n=c.max()+1;S=np.zeros((n,X.shape[1]));np.add.at(S,c,u);V=A@(S.T@S)@A*n/(n-1);s=V.diagonal()**.5;return b,s,b/s,len(y),n
rk=lambda x:pd.Series(x).rank(pct=True).values-.5
def holm(p):
    k=sorted(p,key=p.get);o={};m=0
    for i,a in enumerate(k): m=max(m,min(1,p[a]*(len(k)-i)));o[a]=m
    return o
def sf(t):
    from scipy.stats import norm;return float(norm.sf(t))
def save(n,o): json.dump(o,open(OUT+n,'w'),indent=1,default=lambda v:v.item() if hasattr(v,'item') else str(v))
