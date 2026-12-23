"""Devil's advocate, C1/C2: own combination engine written from PREREG.md. Run from /tmp/work/devil1."""
import json, numpy as np, pandas as pd, sys
from money_inv1 import eq, boot, sh, rng
R='/tmp/e8/raw/dips_income/'; gm=json.load(open(R+'group_map.json')); best=pd.read_parquet('/tmp/e8/raw/t3/best.parquet').best.fillna(0)
A=365**.5
def mix(X,shrink=10,groups=True,weights=None,lagv=2,detail=False):
    X=X['2000-01-01':]; idx=X.index; vol=X.rolling(365,min_periods=180).std().shift(lagv)*A; Y=(X*(.1/vol.clip(lower=1e-4)).clip(upper=5)).where(vol.notna()&X.notna()); W=pd.DataFrame(0.,idx,X.columns)
    for y in range(2005,2026):
        h=Y[:f'{y-1}-12-30']; n=h.notna().sum(); T=(n/365).clip(lower=1); s=(h.mean()/h.std()*A).where((n>=180)&(h.std()>0)); live=s.notna()&(X[:f'{y-1}-12-30'].iloc[-30:].notna().any()); s=s[live]; T=T[live]
        if not len(s): continue
        com=(s*T).sum()/T.sum(); sc=s*T/(T+shrink)+com*shrink/(T+shrink); w=sc.clip(lower=0) if weights is None else sc*0+1.
        if groups: g=pd.Series({k:gm[k] for k in w.index}); w=w/g.map(g.value_counts())
        if w.sum()>0: W.loc[f'{y}',w.index]=(w/w.sum()).values
    m=(Y.fillna(0)*W).sum(axis=1); v=m.where(W.sum(axis=1)>0).rolling(365,min_periods=180).std().shift(lagv)*A; k=(.1/v.clip(lower=1e-4)).clip(upper=3); m=(m*k).where(v.notna(),m)
    return (m,W,Y,k) if detail else m
def add(m,a='2015-01-01',b='2025-06-30',sh_=.2):
    B=best[a:b]; sb=best[best!=0][:].rolling(365,min_periods=180).std().shift(2).reindex(best.index).ffill()*A
    return B, (1-sh_)*B+sh_*m.reindex(B.index).fillna(0)*(.14/.10)
def mt(x):
    s=boot([np.asarray(x)],lambda a:a); return dict(sharpe=sh(x),se=round(float(s.std()/np.std(x)*A),2),per_year=round(100*365*float(np.mean(x)),2))
def rep(m): 
    B,n=add(m); return dict(alone06=mt(m['2006':]),alone18=mt(m['2018':])['sharpe'],alone15=mt(m['2015':])['sharpe'],alone22=mt(m['2022':])['sharpe'],added=eq(B,n))
if __name__=='__main__':
    X=pd.read_parquet(R+'streams.parquet'); O={}; m,W,Y,k=mix(X,detail=True); O['mine']=rep(m)
    th=pd.read_parquet(R+'mix.parquet').mix; O['theirs']=rep(th); O['link mine theirs']=round(float(m['2006':].corr(th['2006':])),3)
    cb=pd.read_parquet(R+'combination.parquet').iloc[:,0]; O['their saved combination']=eq(best['2015':],cb['2015':])
    O['share of variance not theirs']=0
    S={}
    for c in X: 
        x=X[c].dropna(); x=x[x.ne(0).cumsum()>0]; S[c]=[str(x.index[0])[:7],sh(x),sh(x['2018':]) if x['2018':].std()>0 else None,round(float(W[c].mean()),3),round(float(x.abs().max()),3),round(float((x==0).mean()),2)]
    O['streams: start, sharpe, since 2018, mean weight, largest day, zero share']=S
    O['alone late']=rep(mix(pd.read_parquet(R+'streams_late.parquet'))); O['costs x2']=rep(mix(pd.read_parquet(R+'streams_x2.parquet')))
    L1={c:rep(mix(X.drop(columns=c))) for c in X}; O['leave one out: alone, added']={c:[v['alone06']['sharpe'],v['alone18'],v['added'][0]] for c,v in L1.items()}
    G={g:rep(mix(X[[c for c in X if gm[c]!=g]])) for g in sorted(set(gm.values()))}; O['leave a group out']={c:[v['alone06']['sharpe'],v['alone18'],v['added'][0]] for c,v in G.items()}
    B,n=add(m); d=(n*B.std()/n.std()-B); O['gain by year']={int(y):round(100*float(v.sum()),1) for y,v in d.groupby(d.index.year)}; O['alone by year']={int(y):round(sh(v),2) for y,v in m['2006':].groupby(m['2006':].index.year)}
    O['equal weight, groups']=rep(mix(X,weights=1)); O['equal weight, no groups']=rep(mix(X,weights=1,groups=False)); O['shrink 5, 20']=[rep(mix(X,5))['added'],rep(mix(X,20))['added']]
    m.to_frame('m').to_parquet('mymix.parquet'); print(json.dumps(O,indent=0,default=str))
