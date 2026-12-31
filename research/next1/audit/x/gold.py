"""How lucky is gold's 35/138-session pair, before and after 2015? 42 pairs on the engine's own ledger. No form is chosen."""
import sys; sys.path[:0]=['/home/user/mint/research/engines','/home/user/mint/research/institute']
import numpy as np,pandas as pd; from spec import *; import real
F=[20,25,30,35,42,50]; S=[100,120,138,160,180,200,220]
def run(W,sel=None):
    p=W['p'][:-1]; v=evol(p); w0=np.minimum(.12/(np.fmax(v,1e-5)*252**.5),1.); no=np.zeros(len(p)); O={}; H={}
    for a in F:
        for b in S: H[a,b]=np.r_[0.,book(p,np.where(mean(p,a)>mean(p,b),1.,0.),w0,no,.15)][:len(p)]
    V=np.nan_to_num(v,nan=.01); H['mix']=np.mean([H[a,b] for a in F for b in S],0); H['hold']=np.r_[0.,book(p,np.ones(len(p)),w0,no,.15)][:len(p)]
    return pd.DataFrame({k:one(W,h,V)[0] for k,h in H.items()},index=pd.DatetimeIndex(W['days'])),W
def sh(x,ir): e=x-ir; return e.mean()/e.std()*252**.5
for nm,W in(('futures',real.gold()),('fund',real.gld())):
    X,W=run(W); ir=pd.Series(W['ir']/252,X.index); print(nm,X.index[0].date())
    for a,b in(('2002-01-01' if nm=='futures' else '2006-01-01','2015-09-30'),('2015-10-01','2025-06-30'),('2020-01-01','2025-06-30')):
        Y=X[a:b]; t=ir[a:b]; pr=[c for c in X if isinstance(c,tuple)]; q=pd.Series({c:sh(Y[c],t) for c in pr}).sort_values(ascending=False); k=(35,138); e=Y.sub(t,axis=0); 
        d=e['mix']/e['mix'].std()-e[k]/e[k].std(); d=d*e[k].std(); m=d.groupby(d.index.to_period('Q')).sum(); print(a[:4],b[:4],'35/138: Sharpe %.2f rank %d of 42, %.1f/%.1f | middle pair %.2f | mix %.2f, %.1f/%.1f | hold sized %.2f, %.1f/%.1f | mix less 35/138 at equal swing %+.2f (%.2f)'%(q[k],list(q.index).index(k)+1,cagr(Y[k],252),fall(Y[k]),q.median(),sh(Y['mix'],t),cagr(Y['mix'],252),fall(Y['mix']),sh(Y['hold'],t),cagr(Y['hold'],252),fall(Y['hold']),25200*d.mean(),25200*m.std()*len(m)**.5/len(d)))
    pr=[c for c in X if isinstance(c,tuple)]; A={c:sh(X[c][:'2015-09-30'],ir[:'2015-09-30']) for c in pr}; Z={c:sh(X[c]['2015-10':],ir['2015-10':]) for c in pr}; print('rank link of pairs before and after Oct 2015: %.2f'%pd.Series(A).corr(pd.Series(Z),method='spearman'))
