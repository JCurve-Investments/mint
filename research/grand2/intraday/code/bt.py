"""Portfolio simulator. One row per rebalance step; between steps the position is held (constant dollars)."""
import numpy as np,numba as nb
@nb.njit(cache=True)
def sim(tgt,band,ret,retp,cost,can,w0,kappa):
    """tgt K x N target weights (nan = keep); band per contract; ret K x N earned from step k to k+1 by weight held after trading at k; cost per unit traded K x N; can K x N tradeable"""
    K,N=tgt.shape;w=w0.copy();g=np.zeros(K);c=np.zeros(K);to=np.zeros(K);W=np.zeros((K,N),np.float32)
    for k in range(K):
        for i in range(N):
            if can[k,i] and tgt[k,i]==tgt[k,i]:
                d=tgt[k,i]-w[i]
                if abs(d)>band[i]:
                    x=d*kappa if band[i]==0 else (d-band[i] if d>0 else d+band[i])
                    w[i]+=x;c[k]+=abs(x)*cost[k,i];to[k]+=abs(x)
            W[k,i]=w[i];g[k]+=w[i]*ret[k,i];w[i]*=1+retp[k,i]   # position drifts with the price until traded
    return g,c,to,W,w
