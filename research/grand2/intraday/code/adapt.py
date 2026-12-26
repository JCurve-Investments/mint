"""Slopes learnt on the trailing months only (all finished before the month traded)."""
from maker import *
from s4sig import mk,SG,ix
import ridge,pickle,os
_ab={}
def ab(m,h):
    if (m,h) not in _ab: _ab[(m,h)]=ridge.xy([m],h)
    return _ab[(m,h)]
def wts(m,h,win=12,lam=.3,use=None):
    a=[q for q in sorted(U) if '2020-03'<=q<m][-win:];A=np.mean([ab(q,h)[0] for q in a],0);b=np.mean([ab(q,h)[1] for q in a],0)
    P=len(FN);u=np.arange(P) if use is None else np.array([ix[k] for k in use]);A=A[np.ix_(u,u)];w=np.zeros(P);w[u]=np.linalg.solve(A+lam*np.trace(A)/len(u)*np.eye(len(u)),b[u]);return w
def atgt(h,win=12,lam=.3,use=None,mode='rank',excl=1):
    def f(m,d):
        s=np.where(d['ok'],np.nan_to_num(d['X'])@wts(m,h,win,lam,use),np.nan)
        if excl:
            p=np.where(d['ok'],d['raw_prem']*1e4,np.nan);p=p-np.nanmedian(p,1,keepdims=True);s=np.where((p<-20)&(s>0),np.nan,s)
        return weights(d,s,mode)
    return f
